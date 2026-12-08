from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.records import AnomalyEventRecord
from backend.app.repositories.events import list_events, save_events
from backend.app.schemas.research import AnomalyEvent, ScanRequest
from backend.app.services.dataset_service import load_registry
from backend.app.services.inference_service import load_bundle
from ml.detection.event_grouping import group_events
from ml.detection.explanations import explain_event
from ml.detection.scoring import score_model
from ml.detection.severity import severity_from_ratio

router = APIRouter(prefix="/anomalies", tags=["anomalies"])


@router.post("/scan", response_model=list[AnomalyEvent])
def scan(request: ScanRequest, session: Session = Depends(get_db)):
    if request.split not in {"test", "train"}:
        raise HTTPException(status_code=422, detail="split must be train or test")
    try:
        channel = load_registry().load_channel(request.channel_id)
        bundle = load_bundle(channel.channel_id, request.model_name)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Dataset channel or trained checkpoint not found") from error
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Channel not found") from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    telemetry = channel.test[:, 0] if request.split == "test" else channel.train[:, 0]
    scores, predictions = score_model(bundle, telemetry)
    ranges = group_events(scores, predictions, max_gap=request.max_gap)
    run_id = str(uuid4())
    records = []
    threshold = bundle.threshold
    for event in ranges:
        records.append(AnomalyEventRecord(run_id=run_id, channel_id=channel.channel_id,
            spacecraft=channel.spacecraft, model_name=request.model_name, split=request.split,
            start_index=event.start, end_index=event.end, peak_score=event.peak_score,
            mean_score=event.mean_score, severity=severity_from_ratio(event.peak_score, threshold),
            explanation=explain_event(model_name=request.model_name, peak_score=event.peak_score,
                                      threshold=threshold, start=event.start, end=event.end)))
    save_events(session, records)
    return [AnomalyEvent(id=item.id, run_id=item.run_id, channel_id=item.channel_id, spacecraft=item.spacecraft,
                         model_name=item.model_name, split=item.split, start_index=item.start_index,
                         end_index=item.end_index, peak_score=item.peak_score, mean_score=item.mean_score,
                         severity=item.severity, explanation=item.explanation) for item in records]


@router.get("", response_model=list[AnomalyEvent])
def get_anomalies(channel_id: str | None = None, limit: int = Query(default=100, ge=1, le=1000),
                  session: Session = Depends(get_db)):
    return [AnomalyEvent(id=item.id, run_id=item.run_id, channel_id=item.channel_id, spacecraft=item.spacecraft,
                         model_name=item.model_name, split=item.split, start_index=item.start_index,
                         end_index=item.end_index, peak_score=item.peak_score, mean_score=item.mean_score,
                         severity=item.severity, explanation=item.explanation)
            for item in list_events(session, channel_id=channel_id, limit=limit)]
