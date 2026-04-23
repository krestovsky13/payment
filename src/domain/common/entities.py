from abc import ABC
from collections import deque
from collections.abc import Hashable
from dataclasses import dataclass, field
from typing import TypeVar

from src.domain.common.events import DomainEvent

EntityID = TypeVar("EntityID", bound=Hashable)


@dataclass(slots=True)
class Entity[EntityID](ABC):
    uuid: EntityID
    _events: deque[DomainEvent] = field(default_factory=deque, init=False, repr=False)

    def record_event(self, event: DomainEvent) -> None:
        self._events.append(event)

    def pull_events(self) -> deque[DomainEvent]:
        events = self._events.copy()
        self._events.clear()
        return events

    def __eq__(self, other: object) -> bool:
        return type(self) is type(other) and self.uuid == other.uuid  # noqa

    def __hash__(self) -> int:
        return hash(self.uuid)
