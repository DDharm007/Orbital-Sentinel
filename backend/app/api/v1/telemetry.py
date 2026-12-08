from __future__ import annotations

import math

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.research import TelemetryResponse
from backend.app.services.dataset_service import load_registry
from backend.app.services.inference_service import load_bundle

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.get("/{channel_id}", response_model=TelemetryResponse)
def get_telemetry(channel_id: str, split: str = Query(default="test", pattern="^(train|test)$"),
                  offset: int = Query(default=0, ge=0), limit: int = Query(default=2000, ge=1, le=10000),
                  model_name: str | None = None):
    try:
        channel = load_registry().load_channel(channel_id)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail="Channel arrays or dataset labels are not configured") from error
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Channel not found") from error
    values = channel.train[:, 0] if split == "train" else channel.test[:, 0]
    labels = None if split == "train" else channel.labels
    scores = predictions = None
    if model_name:
        try:
            bundle = load_bundle(channel.channel_id, model_name)
            scores, predictions = bundle.predict(values)
        except (ValueError, FileNotFoundError) as error:
            raise HTTPException(status_code=404, detail=f"Model unavailable: {error}") from error
    end = min(len(values), offset + limit)
    points = []
    for index in range(offset, end):
        score = None if scores is None or not math.isfinite(float(scores[index])) else float(scores[index])
        points.append({"timestep": index, "value": float(values[index]),
                       "anomaly_label": None if labels is None else int(labels[index]),
                       "anomaly_score": score,
                       "prediction": None if predictions is None else int(predictions[index])})
    return {"channel_id": channel.channel_id, "spacecraft": channel.spacecraft, "split": split,
            "offset": offset, "total": len(values), "points": points}
