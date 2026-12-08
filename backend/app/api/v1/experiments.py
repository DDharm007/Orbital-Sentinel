from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.records import ExperimentRecord

router = APIRouter(prefix="/experiments", tags=["experiments"])


@router.get("")
def get_experiments(limit: int = Query(default=100, ge=1, le=500), session: Session = Depends(get_db)):
    records = session.scalars(select(ExperimentRecord).order_by(ExperimentRecord.created_at.desc()).limit(limit))
    return [{"id": item.id, "name": item.name, "channel_id": item.channel_id,
             "status": item.status, "metadata": item.metadata_json,
             "created_at": item.created_at.isoformat() if item.created_at else None} for item in records]
