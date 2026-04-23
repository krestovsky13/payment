from uuid import UUID

from pydantic import AnyHttpUrl
from sqlalchemy import select, update

from src.domain.payment.entities import Payment
from src.domain.payment.repositories import PaymentRepository
from src.domain.payment.value_objects import PaymentID
from src.infrastructure.db.models.payment import PaymentModel
from src.infrastructure.db.repositories.base import SQLAlchemyRepo


class SQLAlchemyPaymentRepository(SQLAlchemyRepo, PaymentRepository):
    async def add(self, payment: Payment, idempotency_key: UUID, webhook_url: AnyHttpUrl) -> None:
        self._session.add(PaymentModel.from_entity(payment, idempotency_key, webhook_url))

    async def get_by_id(self, payment_id: PaymentID) -> Payment | None:
        stmt = select(PaymentModel).where(PaymentModel.uuid == payment_id)
        payment: PaymentModel | None = (await self._session.execute(stmt)).scalar_one_or_none()

        return payment.to_entity() if payment else None

    async def get_by_idempotency_key(self, idempotency_key: UUID) -> Payment | None:
        stmt = select(PaymentModel).where(PaymentModel.idempotency_key == idempotency_key)
        payment: PaymentModel | None = (await self._session.execute(stmt)).scalar_one_or_none()

        return payment.to_entity() if payment else None

    async def update_status(self, payment: Payment) -> None:
        stmt = update(PaymentModel).where(PaymentModel.uuid == payment.uuid).values(
            status=payment.status.value,
            processed_at=payment.processed_at,
        )
        await self._session.execute(stmt)
