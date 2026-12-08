from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.research import ChannelSummary
from backend.app.services.dataset_service import list_channels

router = APIRouter(prefix="/channels", tags=["channels"])


@router.get("", response_model=list[ChannelSummary])
def get_channels(spacecraft: str | None = Query(default=None)):
    try:
        return list_channels(spacecraft)
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail="Dataset labels are not configured") from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
