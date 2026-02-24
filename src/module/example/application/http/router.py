from fastapi import APIRouter

from .user import router as user_router


def build_router() -> APIRouter:

    router = APIRouter()
    router.include_router(user_router)

    return router
