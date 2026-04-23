import asyncio

from dishka.integrations.faststream import setup_dishka as faststream_setup_dishka
from faststream import FastStream
from faststream.rabbit import RabbitBroker

from src.core.config import load_config
from src.core.containter import setup_ioc_container
from src.infrastructure.mq.router import register_routers as register_mq_routers
from src.infrastructure.mq.topology import (
    declare_rmq,
)


async def create_consumer() -> FastStream:
    config = load_config()

    container = setup_ioc_container(config)

    broker = await container.get(RabbitBroker)

    await declare_rmq(broker)
    register_mq_routers(broker)

    faststream_setup_dishka(container, broker=broker, auto_inject=True)

    return FastStream(broker)


async def main() -> None:
    app = await create_consumer()
    await app.run()


if __name__ == "__main__":
    asyncio.run(main())
