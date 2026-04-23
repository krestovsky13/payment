from pydantic import BaseModel


class ErrorSchema(BaseModel):
    detail: str


class ApiSchema[DataT: BaseModel](BaseModel):
    data: DataT | None = None
    error: ErrorSchema | None = None
