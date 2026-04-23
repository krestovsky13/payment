from __future__ import annotations

from abc import ABC, abstractmethod
from types import TracebackType
from typing import Generic, TypeVar

SessionType = TypeVar("SessionType")


class UnitOfWork(ABC, Generic[SessionType]):

    def __init__(self, session: SessionType) -> None:
        self.session = session

    async def __aenter__(self) -> UnitOfWork[SessionType]:
        await self.create_transaction()
        return self

    async def __aexit__(
            self,
            exc_type: type[BaseException] | None,
            exc_value: BaseException | None,
            traceback: TracebackType | None,
    ) -> None:
        if exc_type:
            await self.rollback()
        else:
            await self.commit()

        await self.close_transaction()

    @abstractmethod
    async def commit(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def rollback(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def create_transaction(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def close_transaction(self) -> None:
        raise NotImplementedError
