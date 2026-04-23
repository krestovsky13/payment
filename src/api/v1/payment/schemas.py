from datetime import datetime
from decimal import Decimal

from pydantic import AnyHttpUrl, BaseModel

from src.domain.payment.entities import PaymentStatus
from src.domain.payment.value_objects import Currency, PaymentID


class MakePaymentRequest(BaseModel):
    amount: Decimal
    currency: Currency
    description: str
    metadata: dict
    webhook_url: AnyHttpUrl


class MakePaymentResponse(BaseModel):
    payment_id: PaymentID
    status: PaymentStatus
    created_at: datetime


class GetPaymentResponse(BaseModel):
    payment_id: PaymentID
    amount: Decimal
    currency: Currency
    description: str
    metadata: dict
    status: PaymentStatus
    created_at: datetime
    processed_at: datetime | None
