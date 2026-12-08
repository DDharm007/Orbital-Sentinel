import json

from fastapi import APIRouter, HTTPException

from backend.app.services.dataset_service import artifact_root

router = APIRouter(prefix="/evaluations", tags=["evaluation"])


@router.get("/{channel_id}")
def get_evaluation(channel_id: str):
    path = artifact_root() / "evaluation" / channel_id.upper() / "report.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="No verified evaluation report exists for this channel")
    return json.loads(path.read_text(encoding="utf-8"))
