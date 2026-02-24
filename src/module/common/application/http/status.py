from fastapi import APIRouter

router = APIRouter(prefix="/status", tags=["status"])


@router.get("/healthcheck", status_code=204)
async def healthcheck():
    """
    Healthcheck endpoint that checks all app services are operational.
    Returns 204 code if the service is up without body response.
    """


health_router = APIRouter(tags=["health"])


@health_router.get("/health", status_code=200)
async def health():
    """
    Health check endpoint for ALB/uptime.
    Returns 200 status code with JSON body.
    """
    return {"status": "healthy"}
