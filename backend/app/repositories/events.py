from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.records import AnomalyEventRecord


def save_events(session: Session, events: list[AnomalyEventRecord]) -> None:
    session.add_all(events)
    session.commit()


def list_events(session: Session, *, channel_id: str | None = None, limit: int = 100) -> list[AnomalyEventRecord]:
    query = select(AnomalyEventRecord).order_by(AnomalyEventRecord.created_at.desc()).limit(limit)
    if channel_id:
        query = query.where(AnomalyEventRecord.channel_id == channel_id.upper())
    return list(session.scalars(query))
