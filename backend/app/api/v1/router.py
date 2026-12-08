from fastapi import APIRouter
from backend.app.core.config import get_settings
from backend.app.schemas.health import HealthResponse, ReadinessResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", service=get_settings().app_name)


@router.get("/ready", response_model=ReadinessResponse, tags=["system"])
def readiness() -> ReadinessResponse:
    # Storage and dataset checks are added with their owning stages.
    return ReadinessResponse(status="ready", checks={"api": "ok", "dataset": "not_configured"})
