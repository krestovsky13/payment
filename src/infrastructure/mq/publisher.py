from __future__ import annotations

from faststream.rabbit import RabbitBroker

from src.application.common.event_mapping import resolve_event_route
from src.application.ports.mq import EventPublisher, QueueMessage
from src.domain.common.events import DomainEvent


class RabbitEventPublisher(EventPublisher[RabbitBroker]):
    async def publish(self, event: DomainEvent) -> None:
        event_route = resolve_event_route(event)
        queue_message = QueueMessage(
            event=event_route.event_name,
            payload=event,
        )

        await self.broker.publish(
            queue_message.model_dump(),
            exchange=event_route.exchange,
            routing_key=event_route.routing_key,
        )
        print(f"INFO PUBLISH RABBIT EVENT {queue_message.model_dump()}")
        print(f"INFO PUBLISH RABBIT EXCHANGE {event_route.exchange}")
        print(f"INFO PUBLISH RABBIT ROUTING KEY {event_route.routing_key}")
        print(f"INFO PUBLISH RABBIT QUEUES {event_route.queues}")
