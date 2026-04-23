from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4

from pydantic import AnyHttpUrl

from src.domain.common.entities import Entity
from src.domain.payment.events import PaymentCreated
from src.domain.payment.value_objects import PaymentID, Remittance


class PaymentStatus(StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass(slots=True)
class Payment(Entity[PaymentID]):
    remittance: Remittance
    description: str
    metadata: dict
    status: PaymentStatus = field(default=PaymentStatus.PENDING)
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    processed_at: datetime | None = None

    def mark_succeeded(self, processed_at: datetime | None = None) -> None:
        self.status = PaymentStatus.SUCCEEDED
        self.processed_at = processed_at or datetime.now(UTC)

    def mark_failed(self, processed_at: datetime | None = None) -> None:
        self.status = PaymentStatus.FAILED
        self.processed_at = processed_at or datetime.now(UTC)

    @classmethod
    def create(cls, remittance: Remittance, description: str, metadata: dict, webhook_url: AnyHttpUrl) -> Payment:
        payment = Payment(
            uuid=PaymentID(uuid4()),
            remittance=remittance,
            description=description,
            metadata=metadata,
        )

        payment.record_event(
            PaymentCreated(
                payment_id=payment.uuid,
                remittance=payment.remittance,
                webhook_url=webhook_url,
                occurred_at=payment.created_at,
            )
        )
        return payment