from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from typing import NewType
from uuid import UUID

from src.domain.common.value_objects import ValueObject
from src.domain.payment.exceptions import AmountNonZeroException, InvalidAmountException

DecimalLike = str | int | float | Decimal

PaymentID = NewType("PaymentID", UUID)


class Currency(StrEnum):
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"


@dataclass(frozen=True, slots=True)
class Remittance(ValueObject):
    amount: Decimal
    currency: Currency

    def _components(self) -> Iterable[object]:
        return self.amount, self.currency

    @classmethod
    def create(cls, amount: DecimalLike, currency: Currency) -> "Remittance":
        return cls(amount=cls._to_decimal(amount), currency=currency)

    @staticmethod
    def _to_decimal(value: DecimalLike) -> Decimal:
        if isinstance(value, Decimal):
            return value
        elif isinstance(value, (int, float)):
            return Decimal(str(value))
        elif isinstance(value, str):
            return Decimal(value)
        else:
            raise InvalidAmountException(f"Unsupported type: {type(value)}.")

    def _validate(self) -> None:
        if self.amount <= Decimal("0"):
            raise AmountNonZeroException("Amount must be greater than zero.")

    def __str__(self) -> str:
        return f"{self.amount} {self.currency}"
