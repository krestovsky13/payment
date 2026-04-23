from dataclasses import dataclass

from faststream.rabbit import RabbitExchange

from src.infrastructure.mq.topology import PAYMENTS_DLQ, PAYMENTS_DLX, PAYMENTS_EXCHANGE, PAYMENTS_NEW_QUEUE


@dataclass(frozen=True)
class RetryPolicy:
    retry_exchange: RabbitExchange
    retry_routing_key: str
    dlq_exchange: RabbitExchange
    dlq_routing_key: str
    max_retries: int = 3


PAYMENTS_RETRY_POLICY = RetryPolicy(
    retry_exchange=PAYMENTS_EXCHANGE,
    retry_routing_key=PAYMENTS_NEW_QUEUE.routing_key,
    dlq_exchange=PAYMENTS_DLX,
    dlq_routing_key=PAYMENTS_DLQ.routing_key,
)
