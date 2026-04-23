from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, Security
from fastapi.security import APIKeyHeader

from src.core.config import Config, load_config
from src.domain.payment.exceptions import AccessDeniedException

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

ApiKey = Annotated[str, Security(api_key_header)]
AppConfig = Annotated[Config, Depends(load_config)]
IdempotencyKey = Annotated[UUID, Header(alias="Idempotency-Key")]


def verify_api_key(api_key: ApiKey, app_config: AppConfig):
    if api_key != app_config.app.api_key:
        raise AccessDeniedException("Invalid API Key")
