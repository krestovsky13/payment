from datetime import datetime
from decimal import Decimal
from uuid import UUID

from fastapi.encoders import jsonable_encoder
from pydantic import AnyHttpUrl
from sqlalchemy import UUID as SA_UUID
from sqlalchemy import DateTime, Numeric, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.payment.entities import Payment, PaymentStatus
from src.domain.payment.value_objects import Currency, PaymentID, Remittance
from src.infrastructure.db.models.base import TimedBaseModel


class PaymentModel(TimedBaseModel):
    __tablename__ = "payment"

    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(Text)
    metadata_json: Mapped[dict] = mapped_column(JSONB)
    status: Mapped[PaymentStatus] = mapped_column(nullable=False, default=PaymentStatus.PENDING)

    idempotency_key: Mapped[UUID] = mapped_column(SA_UUID(as_uuid=True), nullable=False, index=True, unique=True)
    webhook_url: Mapped[str] = mapped_column(Text, nullable=False)

    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @classmethod
    def from_entity(cls, entity: Payment, idempotency_key: UUID, webhook_url: AnyHttpUrl) -> "PaymentModel":
        return cls(
            uuid=entity.uuid,
            amount=entity.remittance.amount,
            currency=entity.remittance.currency,
            description=entity.description,
            metadata_json=jsonable_encoder(entity.metadata),
            status=entity.status,
            idempotency_key=idempotency_key,
            webhook_url=str(webhook_url),
            processed_at=entity.processed_at,
        )

    def to_entity(self) -> Payment:
        return Payment(
            uuid=PaymentID(self.uuid),
            remittance=Remittance(amount=self.amount, currency=self.currency),
            description=self.description,
            metadata=self.metadata_json,
            status=self.status,
            created_at=self.created_at,
            processed_at=self.processed_at,
        )
