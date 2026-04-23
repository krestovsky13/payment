from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from pydantic import AnyHttpUrl

from src.domain.payment.entities import Payment
from src.domain.payment.value_objects import PaymentID


class PaymentRepository(ABC):
    @abstractmethod
    async def add(self, payment: Payment, idempotency_key: UUID, webhook_url: AnyHttpUrl) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(self, payment_id: PaymentID) -> Payment | None:
        raise NotImplementedError

    @abstractmethod
    async def get_by_idempotency_key(self, idempotency_key: UUID) -> Payment | None:
        raise NotImplementedError

    @abstractmethod
    async def update_status(self, payment: Payment) -> None:
        raise NotImplementedError
