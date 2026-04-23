import asyncio
import random

import httpx
from fastapi.encoders import jsonable_encoder

from src.application.common.exceptions import ProcessingPaymentException
from src.application.ports.interactor import Interactor
from src.application.ports.mq import EventPublisher
from src.application.ports.uow import UnitOfWork
from src.domain.payment.events import PaymentCreated
from src.domain.payment.repositories import PaymentRepository


class ProcessingPaymentInteractor(Interactor[PaymentCreated, None]):
    def __init__(
            self,
            uow: UnitOfWork,
            payment_repo: PaymentRepository,
            publisher: EventPublisher
    ):
        self.uow = uow
        self.payment_repo = payment_repo
        self.publisher = publisher

    @staticmethod
    async def send_webhook(payload: PaymentCreated) -> None:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                await client.post(payload.webhook_url.unicode_string(), json=jsonable_encoder(payload.as_dict()))
        except httpx.HTTPError:
            pass

    @staticmethod
    async def payment_emulation() -> None:
        await asyncio.sleep(random.uniform(2, 5))
        if random.random() > 0.9:
            raise ProcessingPaymentException("Payment processing failed")

    async def __call__(self, event: PaymentCreated, is_final_attempt: bool = False) -> None:
        async with self.uow:
            if not (payment := await self.payment_repo.get_by_id(event.payment_id)):
                return

            try:
                await self.payment_emulation()
            except ProcessingPaymentException:
                if not is_final_attempt:
                    raise
                payment.mark_failed()
            else:
                payment.mark_succeeded()
                await self.send_webhook(event)  # not required for success

            await self.payment_repo.update_status(payment)
