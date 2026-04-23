import asyncio
import contextlib
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dishka import AsyncContainer, Scope
from dishka.integrations.fastapi import setup_dishka as fastapi_setup_dishka
from dishka.integrations.faststream import setup_dishka as faststream_setup_dishka
from fastapi import FastAPI
from faststream.rabbit import RabbitBroker

from src.api.exception_handlers import register_exception_handlers
from src.api.router import register_routers as register_web_routers
from src.core.config import load_config
from src.core.containter import setup_ioc_container
from src.infrastructure.mq.topology import declare_rmq
from src.infrastructure.outbox.worker import OutboxMessageWorker


@asynccontextmanager
async def broker_lifespan(app: FastAPI) -> AsyncIterator[None]:
    container: AsyncContainer = app.state.container
    broker = await container.get(RabbitBroker)

    await declare_rmq(broker)
    faststream_setup_dishka(container=container, broker=broker, auto_inject=True)

    app.state.broker = broker

    yield


@asynccontextmanager
async def outbox_lifespan(app: FastAPI) -> AsyncIterator[None]:
    container: AsyncContainer = app.state.container
    async with container(scope=Scope.REQUEST) as request_container:
        worker = await request_container.get(OutboxMessageWorker)

        task=asyncio.create_task(worker.run())
        try:
            yield
        finally:
            await worker.stop()
            task.cancel()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with contextlib.AsyncExitStack() as stack:
        await stack.enter_async_context(broker_lifespan(app))
        await stack.enter_async_context(outbox_lifespan(app))
        yield

    await app.state.container.close()


def create_app() -> FastAPI:
    config = load_config()

    container = setup_ioc_container(config)

    app = FastAPI(
        lifespan=lifespan,
        debug=config.app.debug,
    )

    app.state.container = container
    fastapi_setup_dishka(container=container, app=app)

    register_web_routers(app)
    register_exception_handlers(app)

    return app
