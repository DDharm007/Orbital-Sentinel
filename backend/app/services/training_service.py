from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from backend.app.core.database import get_session_factory
from backend.app.models.records import ExperimentRecord, ModelMetadataRecord, TrainingJobRecord
from backend.app.services.dataset_service import artifact_root, load_registry
from ml.models.sequence import TrainingConfig
from ml.training.trainer import train_channel_models

logger = logging.getLogger(__name__)


def create_training_job(session, *, channel_id: str) -> TrainingJobRecord:
    job = TrainingJobRecord(id=str(uuid4()), channel_id=channel_id.upper(), status="queued")
    session.add(job)
    session.commit()
    return job


def execute_training_job(job_id: str, channel_id: str, *, epochs: int, sequence_length: int) -> None:
    factory = get_session_factory()
    with factory() as session:
        job = session.get(TrainingJobRecord, job_id)
        if job is None:
            return
        job.status = "running"
        session.commit()
    try:
        data = load_registry().load_channel(channel_id)
        output = artifact_root() / "models" / data.channel_id
        result = train_channel_models(data, output,
            config=TrainingConfig(max_epochs=epochs, sequence_length=sequence_length))
        with factory() as session:
            job = session.get(TrainingJobRecord, job_id)
            job.status = "completed"
            job.finished_at = datetime.now(timezone.utc)
            job.result_json = {"channel_id": data.channel_id, "models": list(result["models"]),
                               "run_file": str(output / "training-run.json")}
            session.add(ExperimentRecord(id=job_id, name=f"{data.channel_id}-model-comparison",
                channel_id=data.channel_id, status="completed", metadata_json=job.result_json))
            for model_name, values in result["models"].items():
                session.add(ModelMetadataRecord(channel_id=data.channel_id, model_name=model_name,
                    checkpoint_path=values["checkpoint"], metadata_json={key: value for key, value in values.items() if key != "checkpoint"}))
            session.commit()
    except Exception as error:
        logger.exception("Training job %s failed", job_id)
        with factory() as session:
            job = session.get(TrainingJobRecord, job_id)
            if job:
                job.status = "failed"
                job.error = type(error).__name__
                job.finished_at = datetime.now(timezone.utc)
                session.commit()


def serialize_job(job: TrainingJobRecord) -> dict:
    return {"job_id": job.id, "channel_id": job.channel_id, "status": job.status,
            "error": job.error, "created_at": job.created_at.isoformat() if job.created_at else None}
