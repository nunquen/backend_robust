from fastapi import APIRouter

from .status import router as status_router, health_router


def build_router() -> APIRouter:

    router = APIRouter()
    router.include_router(status_router)
    router.include_router(health_router)

    return router
