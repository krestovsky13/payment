from src.application.common.exceptions import DoesNotExistException
from src.application.ports.interactor import Interactor
from src.application.ports.uow import UnitOfWork
from src.domain.payment.entities import Payment, PaymentID
from src.domain.payment.repositories import PaymentRepository


class GetPaymentInteractor(Interactor[PaymentID, Payment]):
    def __init__(
            self,
            uow: UnitOfWork,
            payment_repo: PaymentRepository,
    ):
        self.uow = uow
        self.payment_repo = payment_repo

    async def __call__(self, payment_id: PaymentID) -> Payment:
        async with self.uow:
            if payment := await self.payment_repo.get_by_id(payment_id):
                return payment

            raise DoesNotExistException("Payment not found")
