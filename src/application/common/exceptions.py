from typing import ClassVar

from starlette import status


class ApplicationException(Exception):
    status_code: ClassVar[int] = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(self, detail: str) -> None:
        self.detail = detail

    def __str__(self) -> str:
        return self.detail


class InvalidMessageException(ApplicationException):
    status_code: ClassVar[int] = status.HTTP_400_BAD_REQUEST


class DoesNotExistException(ApplicationException):
    status_code: ClassVar[int] = status.HTTP_404_NOT_FOUND


class ProcessingPaymentException(ApplicationException):
    status_code: ClassVar[int] = status.HTTP_400_BAD_REQUEST
