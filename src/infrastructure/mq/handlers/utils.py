from functools import wraps
from typing import Any, TypeVar, cast

from faststream.message import decode_message
from faststream.rabbit import RabbitBroker, RabbitMessage

from src.application.common.event_mapping import DOMAIN_EVENT_TYPES
from src.application.ports.mq import QueueMessage
from src.domain.common.events import DomainEvent
from src.infrastructure.mq.retry_policy import RetryPolicy

T = TypeVar("T", bound=DomainEvent)


def decode_queue_message(message: RabbitMessage, event_cls: type[T]) -> QueueMessage[T]:
    body = cast(dict[str, Any], decode_message(message))

    event_name = body.get("event")
    if event_name is None:
        raise ValueError("Missing 'event' field in message body")

    expected_cls = DOMAIN_EVENT_TYPES.get(event_name)
    if expected_cls is None:
        raise ValueError(f"Unknown event type: {event_name}")
    if expected_cls is not event_cls:
        raise ValueError(f"Expected {event_cls.__name__}, got {event_name}")

    return QueueMessage[event_cls].model_validate(body)  # type: ignore


def get_retry_count(message: RabbitMessage) -> int:
    return int(message.headers.get("x-retry-count", 0))


def with_retry(policy: RetryPolicy):
    def decorator(func):
        @wraps(func)
        async def wrapper(
                message: RabbitMessage,
                broker: RabbitBroker,
                **kwargs,
        ) -> None:
            retry_count = get_retry_count(message)

            if retry_count >= policy.max_retries:
                await func(message=message, broker=broker, **kwargs)
                await broker.publish(
                    message.body,
                    exchange=policy.dlq_exchange,
                    routing_key=policy.dlq_routing_key,
                    headers={**message.headers, "x-retry-count": retry_count},
                )
                await message.ack()
                return
            try:
                await func(message=message, broker=broker, **kwargs)
                await message.ack()
            except Exception as e:
                await broker.publish(
                    message.body,
                    exchange=policy.retry_exchange,
                    routing_key=f"payments.retry.{retry_count + 1}",
                    headers={**message.headers, "x-retry-count": retry_count + 1, "x-error": str(e)},
                )
                await message.ack()

        return wrapper

    return decorator
