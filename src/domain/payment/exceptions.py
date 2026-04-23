from typing import ClassVar

from starlette import status

from src.domain.common.exceptions import DomainException


class AccessDeniedException(DomainException):
    status_code: ClassVar[int] = status.HTTP_403_FORBIDDEN


class AmountNonZeroException(DomainException):
    status_code: ClassVar[int] = status.HTTP_422_UNPROCESSABLE_CONTENT


class InvalidAmountException(DomainException):
    status_code: ClassVar[int] = status.HTTP_422_UNPROCESSABLE_CONTENT
