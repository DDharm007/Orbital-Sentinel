from fastapi import APIRouter
from backend.app.core.config import get_settings
from backend.app.core.database import database_probe
from backend.app.schemas.health import HealthResponse, ReadinessResponse
from backend.app.services.dataset_service import dataset_root
from backend.app.api.v1 import anomalies, channels, datasets, evaluations, experiments, models, simulations, telemetry, training

router = APIRouter()
for child in (datasets.router, channels.router, telemetry.router, models.router, training.router,
              anomalies.router, evaluations.router, simulations.router, experiments.router):
    router.include_router(child)


@router.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok", service=get_settings().app_name)


@router.get("/ready", response_model=ReadinessResponse, tags=["system"])
def readiness() -> ReadinessResponse:
    database_ok = database_probe()
    root = dataset_root()
    dataset_ready = (root / "labeled_anomalies.csv").is_file() or (root / "data" / "labeled_anomalies.csv").is_file()
    return ReadinessResponse(status="ready" if database_ok else "not_ready",
        checks={"api": "ok", "database": "ok" if database_ok else "unavailable",
                "dataset": "configured" if dataset_ready else "not_configured", "environment": get_settings().app_env})
