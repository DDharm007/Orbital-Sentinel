from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from backend.app.services.dataset_service import artifact_root
from ml.inference.model_loader import load_model_bundle
from ml.models.model_registry import model_names


@lru_cache(maxsize=32)
def _load_bundle(directory: str):
    return load_model_bundle(directory)


def available_models(channel_id: str) -> list[dict]:
    directory = artifact_root() / "models" / channel_id.upper()
    results = []
    for name in model_names():
        model_dir = directory / name
        if name == "isolation_forest":
            checkpoint = model_dir / "model.joblib"
        else:
            checkpoint = model_dir / "best.pt"
        metadata = model_dir / "metadata.json"
        available = checkpoint.is_file() and metadata.is_file()
        metadata_values = {}
        if available:
            import json
            metadata_values = json.loads(metadata.read_text(encoding="utf-8"))
        results.append({"name": name, "available": available,
                        "checkpoint": str(checkpoint) if available else None,
                        "threshold": float(metadata_values["threshold"]) if available else None,
                        "config": metadata_values.get("config"), "best_epoch": metadata_values.get("best_epoch"),
                        "best_validation_loss": metadata_values.get("best_validation_loss"),
                        "train_loss": metadata_values.get("train_loss"),
                        "validation_loss": metadata_values.get("validation_loss")})
    return results


def load_bundle(channel_id: str, model_name: str):
    if model_name not in model_names():
        raise ValueError(f"Unknown model {model_name}")
    directory = artifact_root() / "models" / channel_id.upper() / model_name
    return _load_bundle(str(directory))
