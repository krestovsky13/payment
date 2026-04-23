from collections.abc import AsyncIterable

from dishka import AsyncContainer, Provider, Scope, from_context, make_async_container, provide, provide_all
from faststream.rabbit import RabbitBroker
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from src.application.payments.use_cases.get_payment import GetPaymentInteractor
from src.application.payments.use_cases.make_payment import MakePaymentInteractor
from src.application.payments.use_cases.processing_payment import ProcessingPaymentInteractor
from src.application.ports.mq import EventPublisher
from src.application.ports.outbox import OutboxMessageRepository
from src.application.ports.uow import UnitOfWork
from src.core.config import AppConfig, Config
from src.domain.payment.repositories import PaymentRepository
from src.infrastructure.db.config import DBConfig
from src.infrastructure.db.repositories.outbox import SqlAlchemyOutboxMessageRepository
from src.infrastructure.db.repositories.payment import SQLAlchemyPaymentRepository
from src.infrastructure.db.session import create_db_engine, create_db_session_factory
from src.infrastructure.db.uow import SQlAlchemyUoW
from src.infrastructure.mq.config import MQConfig
from src.infrastructure.mq.publisher import RabbitEventPublisher
from src.infrastructure.outbox.worker import OutboxMessageWorker


class ConfigProvider(Provider):
    scope = Scope.APP

    config = from_context(Config)
    app_config = from_context(AppConfig)
    db_config = from_context(DBConfig)
    mq_config = from_context(MQConfig)


class MQProvider(Provider):
    scope = Scope.APP

    @provide(scope=Scope.APP)
    async def provide_mq_connection(self, mq_config: MQConfig) -> AsyncIterable[RabbitBroker]:
        async with RabbitBroker(mq_config.url) as broker:
            await broker.start()
            yield broker

    rabbit_pub = provide(
        source=RabbitEventPublisher,
        provides=EventPublisher,
        scope=Scope.APP,
    )


class DBProvider(Provider):
    @provide(scope=Scope.APP)
    def provide_engine(self, db_config: DBConfig, app_config: AppConfig) -> AsyncEngine:
        return create_db_engine(db_config, app_config)

    @provide(scope=Scope.APP)
    def provide_session_factory(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return create_db_session_factory(engine)

    @provide(scope=Scope.REQUEST)
    async def provide_session(
            self,
            session_factory: async_sessionmaker[AsyncSession],
    ) -> AsyncIterable[AsyncSession]:
        async with session_factory() as session:
            yield session

    sa_uow = provide(
        source=SQlAlchemyUoW,
        provides=UnitOfWork,
        scope=Scope.REQUEST,
    )


class RepositoryProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def payment_repo(self, uow: UnitOfWork) -> PaymentRepository:
        return SQLAlchemyPaymentRepository(uow.session)

    @provide
    def outbox_repo(self, uow: UnitOfWork) -> OutboxMessageRepository:
        return SqlAlchemyOutboxMessageRepository(uow.session)


class InteractorProvider(Provider):
    scope = Scope.REQUEST

    interactors = provide_all(
        MakePaymentInteractor,
        GetPaymentInteractor,
        ProcessingPaymentInteractor,
    )


class WorkerProvider(Provider):
    scope = Scope.REQUEST

    workers = provide_all(OutboxMessageWorker)


def setup_ioc_container(config: Config) -> AsyncContainer:
    container = make_async_container(
        ConfigProvider(),
        MQProvider(),
        DBProvider(),
        RepositoryProvider(),
        InteractorProvider(),
        WorkerProvider(),
        context={
            Config: config,
            AppConfig: config.app,
            DBConfig: config.db,
            MQConfig: config.mq,
        },
    )

    return container
