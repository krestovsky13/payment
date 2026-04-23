from datetime import datetime

from fastapi.encoders import jsonable_encoder
from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.application.ports.outbox import OutboxMessage
from src.infrastructure.db.models.base import TimedBaseModel


class OutboxMessageModel(TimedBaseModel):
    __tablename__ = "outbox"

    topic: Mapped[str] = mapped_column(String(128), nullable=False)
    event: Mapped[str] = mapped_column(String(128), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @classmethod
    def from_entity(cls, entity: OutboxMessage) -> "OutboxMessageModel":
        return cls(
            uuid=entity.uuid,
            topic=entity.topic,
            event=entity.event,
            payload=jsonable_encoder(entity.payload),
            published_at=entity.published_at,
        )

    def to_entity(self) -> OutboxMessage:
        return OutboxMessage(
            uuid=self.uuid,
            topic=self.topic,
            event=self.event,
            payload=self.payload,
            published_at=self.published_at,
        )

