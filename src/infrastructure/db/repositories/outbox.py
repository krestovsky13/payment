from collections.abc import Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select, update

from src.application.ports.outbox import OutboxMessage, OutboxMessageRepository
from src.infrastructure.db.models.outbox import OutboxMessageModel
from src.infrastructure.db.repositories.base import SQLAlchemyRepo


class SqlAlchemyOutboxMessageRepository(SQLAlchemyRepo, OutboxMessageRepository):
    async def add_messages(self, messages: Sequence[OutboxMessage]) -> None:
        self._session.add_all(
            OutboxMessageModel.from_entity(message) for message in messages
        )

    async def get_unpublished(self, limit: int = 100) -> Sequence[OutboxMessage]:
        stmt = (
            select(OutboxMessageModel)
            .where(OutboxMessageModel.published_at.is_(None))
            .order_by(OutboxMessageModel.created_at.asc())
            .limit(limit)
        )
        results = (await self._session.execute(stmt)).scalars().all()

        return [message.to_entity() for message in results]

    async def mark_published(self, message_ids: Sequence[UUID]) -> None:
        stmt = (
            update(OutboxMessageModel)
            .where(OutboxMessageModel.uuid.in_(message_ids))
            .values(published_at=datetime.now(UTC))
        )
        await self._session.execute(stmt)
