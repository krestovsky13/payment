
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine

from src.core.config import AppConfig
from src.infrastructure.db.config import DBConfig


def create_db_engine(db_config: DBConfig, app_config: AppConfig) -> AsyncEngine:
    engine = create_async_engine(
        url=db_config.url,
        echo=app_config.debug,
    )
    return engine


def create_db_session_factory(engine: AsyncEngine) -> async_sessionmaker:
    session_factory = async_sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    return session_factory
