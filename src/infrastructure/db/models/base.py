import datetime
from uuid import UUID, uuid4

from sqlalchemy import UUID as SA_UUID
from sqlalchemy import MetaData, sql
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, registry
from sqlalchemy.sql.schema import _NamingSchemaTD  # noqa

POSTGRES_INDEXES_NAMING_CONVENTION = _NamingSchemaTD(
    ix="%(column_0_label)s_idx",
    uq="%(table_name)s_%(column_0_name)s_key",
    ck="%(table_name)s_%(constraint_name)s_check",
    fk="%(table_name)s_%(column_0_name)s_fkey",
    pk="%(table_name)s_pkey",
)

mapper_registry = registry(metadata=MetaData(naming_convention=POSTGRES_INDEXES_NAMING_CONVENTION))


class BaseModel(DeclarativeBase):
    registry = mapper_registry
    metadata = mapper_registry.metadata

    uuid: Mapped[UUID] = mapped_column(SA_UUID(as_uuid=True), primary_key=True, default=uuid4)


class TimedBaseModel(BaseModel):
    __abstract__ = True

    created_at: Mapped[datetime.datetime] = mapped_column(nullable=False, server_default=sql.func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(
        nullable=False,
        server_default=sql.func.now(),
        onupdate=sql.func.now(),
    )
