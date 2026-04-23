import uuid
from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.application.common.event_mapping import DOMAIN_EVENT_TYPES, resolve_event_route
from src.application.common.exceptions import ApplicationException
from src.domain.common.events import DomainEvent


@dataclass(slots=True)
class OutboxMessage:
    uuid: UUID
    topic: str
    event: str
    payload: dict
    published_at: datetime | None

    @classmethod
    def from_event(cls, event: DomainEvent) -> "OutboxMessage":
        event_route = resolve_event_route(event)

        return cls(
            uuid=uuid.uuid4(),
            topic=event_route.exchange,
            event=event_route.event_name,
            payload=event.as_dict(),
            published_at=None,
        )

    def to_event(self) -> DomainEvent:
        event_cls = DOMAIN_EVENT_TYPES.get(self.event)
        if event_cls is None:
            raise ApplicationException(f"No domain event class for: {self.event}")
        return event_cls(**self.payload)


class OutboxMessageRepository(ABC):
    @abstractmethod
    async def add_messages(self, messages: Sequence[OutboxMessage]) -> None:
        raise NotImplementedError

    @abstractmethod
    async def get_unpublished(self, limit: int = 100) -> Sequence[OutboxMessage]:
        raise NotImplementedError

    @abstractmethod
    async def mark_published(self, message_ids: Sequence[UUID]) -> None:
        raise NotImplementedError
