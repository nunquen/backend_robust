from fastapi import APIRouter

from .item import router as item_router


def build_router() -> APIRouter:
    router = APIRouter()
    router.include_router(item_router)
    return router
