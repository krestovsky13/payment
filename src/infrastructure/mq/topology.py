from faststream.rabbit import ExchangeType, RabbitBroker, RabbitExchange, RabbitQueue

PAYMENTS_DLX = RabbitExchange(
    name="payments.dlx",
    type=ExchangeType.DIRECT,
    durable=True,
)

PAYMENTS_EXCHANGE = RabbitExchange(
    name="payments.exchange",
    type=ExchangeType.DIRECT,
    durable=True,
)

PAYMENTS_DLQ = RabbitQueue(
    name="payments.dlq",
    durable=True,
    routing_key="payment.failed",
)

PAYMENTS_NEW_QUEUE = RabbitQueue(
    name="payments.new",
    durable=True,
    routing_key="payment.created",
    arguments={
        "x-dead-letter-exchange": "payments.exchange",
        "x-dead-letter-routing-key": "payments.retry.1",
    },
)

PAYMENTS_RETRY_QUEUE_1 = RabbitQueue(
    name="payments.retry.1",
    durable=True,
    routing_key="payments.retry.1",
    arguments={
        "x-message-ttl": 10_000,
        "x-dead-letter-exchange": "payments.exchange",
        "x-dead-letter-routing-key": "payment.created",
    },
)

PAYMENTS_RETRY_QUEUE_2 = RabbitQueue(
    name="payments.retry.2",
    durable=True,
    routing_key="payments.retry.2",
    arguments={
        "x-message-ttl": 30_000,
        "x-dead-letter-exchange": "payments.exchange",
        "x-dead-letter-routing-key": "payment.created",
    },
)

PAYMENTS_RETRY_QUEUE_3 = RabbitQueue(
    name="payments.retry.3",
    durable=True,
    routing_key="payments.retry.3",
    arguments={
        "x-message-ttl": 60_000,
        "x-dead-letter-exchange": "payments.exchange",
        "x-dead-letter-routing-key": "payment.created",
    },
)


async def declare_rmq(broker: RabbitBroker) -> None:
    channel = await broker._channel.get_underlay_channel() # type: ignore

    await broker.declare_exchange(PAYMENTS_DLX)
    await broker.declare_exchange(PAYMENTS_EXCHANGE)
    await broker.declare_queue(PAYMENTS_DLQ)
    await broker.declare_queue(PAYMENTS_NEW_QUEUE)
    await broker.declare_queue(PAYMENTS_RETRY_QUEUE_1)
    await broker.declare_queue(PAYMENTS_RETRY_QUEUE_2)
    await broker.declare_queue(PAYMENTS_RETRY_QUEUE_3)

    await channel.queue_bind(
        queue=PAYMENTS_NEW_QUEUE.name,
        exchange=PAYMENTS_EXCHANGE.name,
        routing_key=PAYMENTS_NEW_QUEUE.routing_key,
    )
    await channel.queue_bind(
        queue=PAYMENTS_RETRY_QUEUE_1.name,
        exchange=PAYMENTS_EXCHANGE.name,
        routing_key=PAYMENTS_RETRY_QUEUE_1.routing_key,
    )
    await channel.queue_bind(
        queue=PAYMENTS_RETRY_QUEUE_2.name,
        exchange=PAYMENTS_EXCHANGE.name,
        routing_key=PAYMENTS_RETRY_QUEUE_2.routing_key,
    )
    await channel.queue_bind(
        queue=PAYMENTS_RETRY_QUEUE_3.name,
        exchange=PAYMENTS_EXCHANGE.name,
        routing_key=PAYMENTS_RETRY_QUEUE_3.routing_key,
    )
    await channel.queue_bind(
        queue=PAYMENTS_DLQ.name,
        exchange=PAYMENTS_DLX.name,
        routing_key=PAYMENTS_DLQ.routing_key,
    )

