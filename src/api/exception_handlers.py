from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.requests import Request

from src.api.v1.common.schemas import ApiSchema, ErrorSchema
from src.application.common.exceptions import ApplicationException, DoesNotExistException, InvalidMessageException
from src.domain.common.exceptions import DomainException
from src.domain.payment.exceptions import AccessDeniedException, AmountNonZeroException, InvalidAmountException


def exception_schema_mapper(exception: Exception) -> ApiSchema:
    return ApiSchema(error=ErrorSchema(detail=str(exception)))


async def common_exception_handler(request: Request, exception: Exception) -> JSONResponse:
    exc_schema = exception_schema_mapper(exception)
    return JSONResponse(status_code=exception.status_code, content=exc_schema.model_dump())  # type: ignore


async def validation_exception_handler(request: Request, exception: Exception) -> JSONResponse:
    exc_schema = exception_schema_mapper(exception)
    return JSONResponse(status_code=422, content=exc_schema.model_dump())


async def infra_exception_handler(request: Request, exception: Exception) -> JSONResponse:
    exc_schema = exception_schema_mapper(exception)
    print(exc_schema.model_dump())
    return JSONResponse(status_code=500, content="Internal Server Error")


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(Exception, infra_exception_handler)
    app.add_exception_handler(SQLAlchemyError, infra_exception_handler)
    app.add_exception_handler(ApplicationException, infra_exception_handler)

    app.add_exception_handler(DoesNotExistException, common_exception_handler)
    app.add_exception_handler(DomainException, common_exception_handler)
    app.add_exception_handler(AccessDeniedException, common_exception_handler)
    app.add_exception_handler(InvalidAmountException, validation_exception_handler)
    app.add_exception_handler(AmountNonZeroException, validation_exception_handler)
    app.add_exception_handler(InvalidMessageException, validation_exception_handler)

