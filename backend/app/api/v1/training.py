from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.records import TrainingJobRecord
from backend.app.schemas.research import TrainingJobResponse, TrainingRequest
from backend.app.services.dataset_service import load_registry
from backend.app.services.training_service import create_training_job, execute_training_job, serialize_job

router = APIRouter(prefix="/training", tags=["training"])


@router.post("", response_model=TrainingJobResponse, status_code=202)
def start_training(request: TrainingRequest, background: BackgroundTasks, session: Session = Depends(get_db)):
    try:
        registry = load_registry()
        if request.channel_id.upper() not in registry.channels:
            raise HTTPException(status_code=404, detail="Channel not found")
        if len(registry.labels[request.channel_id.upper()]) != 1:
            raise HTTPException(status_code=409, detail="Channel has ambiguous source labels")
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail="Dataset is not configured") from error
    job = create_training_job(session, channel_id=request.channel_id)
    background.add_task(execute_training_job, job.id, job.channel_id,
                        epochs=request.epochs, sequence_length=request.sequence_length)
    return serialize_job(job)


@router.get("/{job_id}", response_model=TrainingJobResponse)
def get_training_job(job_id: str, session: Session = Depends(get_db)):
    job = session.get(TrainingJobRecord, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Training job not found")
    return serialize_job(job)
