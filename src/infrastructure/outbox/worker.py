import asyncio

from src.application.ports.mq import EventPublisher
from src.application.ports.outbox import OutboxMessageRepository
from src.application.ports.uow import UnitOfWork
from src.application.ports.worker import Worker
from src.core.config import AppConfig


class OutboxMessageWorker(Worker):
    def __init__(
            self,
            uow: UnitOfWork,
            outbox_repo: OutboxMessageRepository,
            publisher: EventPublisher,
            app_config: AppConfig,
    ):
        self.outbox_repo = outbox_repo
        self.publisher = publisher
        self.uow = uow
        self.app_config = app_config
        self._stop_event = asyncio.Event()

    async def stop(self) -> None:
        self._stop_event.set()

    async def run(self):
        while not self._stop_event.is_set():
            try:
                async with self.uow:
                    messages = await self.outbox_repo.get_unpublished()
                    if messages:
                        for msg in messages:
                            event = msg.to_event()
                            await self.publisher.publish(event)
                        await self.outbox_repo.mark_published([msg.uuid for msg in messages])
            except Exception as e:
                print(e)

            await asyncio.sleep(self.app_config.outbox_poll_interval)
