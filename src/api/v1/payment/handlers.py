
from dishka.integrations.fastapi import DishkaRoute, FromDishka
from fastapi import APIRouter
from starlette import status

from src.api.deps import IdempotencyKey
from src.api.v1.common.schemas import ApiSchema
from src.api.v1.payment.schemas import GetPaymentResponse, MakePaymentRequest, MakePaymentResponse
from src.application.payments.use_cases.get_payment import GetPaymentInteractor
from src.application.payments.use_cases.make_payment import MakePaymentCommand, MakePaymentInteractor
from src.domain.payment.value_objects import PaymentID, Remittance

router = APIRouter(prefix="/payments", tags=["payment"], route_class=DishkaRoute)


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def make_payment(
        idempotency_key: IdempotencyKey,
        data: MakePaymentRequest,
        interactor: FromDishka[MakePaymentInteractor],
) -> ApiSchema[MakePaymentResponse]:
    command = MakePaymentCommand(
        idempotency_key=idempotency_key,
        remittance=Remittance(
            amount=data.amount,
            currency=data.currency,
        ),
        **data.model_dump(),
    )

    payment = await interactor(command)

    return ApiSchema(data=MakePaymentResponse(
        payment_id=payment.uuid,
        status=payment.status,
        created_at=payment.created_at,
    ))


@router.get("/{payment_uuid}", status_code=status.HTTP_200_OK)
async def get_payment(
        payment_uuid: PaymentID,
        interactor: FromDishka[GetPaymentInteractor],
) -> ApiSchema[GetPaymentResponse]:
    payment = await interactor(payment_uuid)

    return ApiSchema(data=GetPaymentResponse(
        payment_id=payment.uuid,
        amount=payment.remittance.amount,
        currency=payment.remittance.currency,
        description=payment.description,
        metadata=payment.metadata,
        status=payment.status,
        created_at=payment.created_at,
        processed_at=payment.processed_at,
    ))
