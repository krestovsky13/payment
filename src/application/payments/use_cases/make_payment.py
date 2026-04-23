from uuid import UUID

from pydantic import AnyHttpUrl, BaseModel

from src.application.ports.interactor import Interactor
from src.application.ports.outbox import OutboxMessage, OutboxMessageRepository
from src.application.ports.uow import UnitOfWork
from src.domain.payment.entities import Payment
from src.domain.payment.repositories import PaymentRepository
from src.domain.payment.value_objects import Remittance


class MakePaymentCommand(BaseModel):
    idempotency_key: UUID
    remittance: Remittance
    description: str
    metadata: dict
    webhook_url: AnyHttpUrl


class MakePaymentInteractor(Interactor[MakePaymentCommand, Payment]):
    def __init__(
            self,
            uow: UnitOfWork,
            payment_repo: PaymentRepository,
            outbox_repo: OutboxMessageRepository,
    ):
        self.uow = uow
        self.payment_repo = payment_repo
        self.outbox_repo = outbox_repo

    async def __call__(self, command: MakePaymentCommand) -> Payment:
        async with self.uow:
            if payment := await self.payment_repo.get_by_idempotency_key(command.idempotency_key):
                return payment

            payment = Payment.create(
                remittance=command.remittance,
                description=command.description,
                metadata=command.metadata,
                webhook_url=command.webhook_url,
            )
            await self.payment_repo.add(
                payment=payment,
                idempotency_key=command.idempotency_key,
                webhook_url=command.webhook_url,
            )

            messages = [OutboxMessage.from_event(event=event) for event in payment.pull_events()]
            await self.outbox_repo.add_messages(messages)

        return payment
