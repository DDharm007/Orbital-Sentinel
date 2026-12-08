from fastapi import APIRouter

from backend.app.schemas.research import DatasetSummary
from backend.app.services.dataset_service import dataset_summary

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("", response_model=list[DatasetSummary])
def get_datasets():
    return [dataset_summary()]
