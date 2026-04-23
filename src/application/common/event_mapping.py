from dataclasses import dataclass

from src.application.common.exceptions import ApplicationException
from src.domain.common.events import DomainEvent
from src.domain.payment.events import PaymentCreated


@dataclass(frozen=True, slots=True)
class EventRoute:
    exchange: str
    routing_key: str
    queues: list[str]
    event_name: str


DOMAIN_EVENT_TYPES: dict[str, type[DomainEvent]] = {
    "PaymentCreated": PaymentCreated,
}

DOMAIN_EVENT_MAP: dict[type[DomainEvent], EventRoute] = {
    PaymentCreated: EventRoute(
        exchange="payments.exchange",
        routing_key="payment.created",
        queues=[
            "payments.new",
        ],
        event_name="PaymentCreated",
    )
}


def resolve_event_route(event: DomainEvent) -> EventRoute:
    event_type = type(event)
    if event_type not in DOMAIN_EVENT_MAP:
        raise ApplicationException(f"No mapping for domain event: {event_type.__name__}")

    event_route = DOMAIN_EVENT_MAP[event_type]

    return event_route
