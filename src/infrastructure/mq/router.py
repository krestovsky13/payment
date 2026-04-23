from faststream.rabbit import RabbitBroker

from src.infrastructure.mq.handlers.payments import amqp_router


def register_routers(app: RabbitBroker):
    app.include_router(amqp_router)
