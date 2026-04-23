from dataclasses import dataclass

from pydantic import AnyHttpUrl

from src.domain.common.events import DomainEvent
from src.domain.payment.value_objects import PaymentID, Remittance


@dataclass(frozen=True, slots=True)
class PaymentCreated(DomainEvent):
    payment_id: PaymentID
    remittance: Remittance
    webhook_url: AnyHttpUrl
