from fastapi import APIRouter

from backend.app.schemas.research import ModelSummary
from backend.app.services.inference_service import available_models

router = APIRouter(prefix="/models", tags=["models"])


@router.get("/{channel_id}", response_model=list[ModelSummary])
def get_models(channel_id: str):
    return available_models(channel_id)
