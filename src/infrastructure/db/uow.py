from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.ports.uow import UnitOfWork


class SQlAlchemyUoW(UnitOfWork[AsyncSession]):
    async def commit(self) -> None:
        try:
            await self.session.commit()
        except SQLAlchemyError as err:
            await self.rollback()
            raise err

    async def rollback(self) -> None:
        try:
            await self.session.rollback()
        except SQLAlchemyError as err:
            raise err

    async def create_transaction(self) -> None:
        await self.session.begin()

    async def close_transaction(self) -> None:
        await self.session.close()
