from dishka.integrations.faststream import FromDishka
from faststream.rabbit import RabbitBroker, RabbitMessage, RabbitRouter

from src.application.payments.use_cases.processing_payment import ProcessingPaymentInteractor
from src.domain.payment.events import PaymentCreated
from src.infrastructure.mq.handlers.utils import decode_queue_message, get_retry_count, with_retry
from src.infrastructure.mq.retry_policy import PAYMENTS_RETRY_POLICY
from src.infrastructure.mq.topology import PAYMENTS_EXCHANGE, PAYMENTS_NEW_QUEUE

amqp_router = RabbitRouter()


@amqp_router.subscriber(PAYMENTS_NEW_QUEUE, exchange=PAYMENTS_EXCHANGE, no_ack=True)
@with_retry(PAYMENTS_RETRY_POLICY)
async def processing_payment(
        message: RabbitMessage,
        broker: FromDishka[RabbitBroker],
        use_case: FromDishka[ProcessingPaymentInteractor]):
    try:
        queue_msg = decode_queue_message(message, PaymentCreated)
    except Exception:
        await message.reject(requeue=False)
        return

    is_final_attempt = get_retry_count(message) >= PAYMENTS_RETRY_POLICY.max_retries

    await use_case(
        queue_msg.payload,
        is_final_attempt=is_final_attempt,
    )
