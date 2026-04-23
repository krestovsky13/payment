from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from pydantic import BaseModel

from src.domain.common.events import DomainEvent

BrokerConnection = TypeVar("BrokerConnection")


class QueueMessage[T: DomainEvent](BaseModel):
    event: str
    payload: T


class EventPublisher(ABC, Generic[BrokerConnection]):
    def __init__(self, broker: BrokerConnection) -> None:
        self.broker = broker

    @abstractmethod
    async def publish(self, event: DomainEvent) -> None:
        raise NotImplementedError
