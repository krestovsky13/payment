from fastapi import APIRouter, Depends, FastAPI

from src.api.deps import verify_api_key
from src.api.v1.router import router as v1_router

router = APIRouter(prefix="/api", dependencies=[Depends(verify_api_key)])

router.include_router(v1_router)


def register_routers(app: FastAPI):
    app.include_router(router)
