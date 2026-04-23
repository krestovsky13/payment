from abc import ABC
from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class DomainEvent(ABC):
    occurred_at: datetime

    def as_dict(self) -> dict:
        return asdict(self)
