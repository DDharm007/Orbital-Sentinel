from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ml.models.isolation_forest import IsolationForestDetector
from ml.models.model_registry import build_model
from ml.models.sequence import TrainingConfig
from ml.training.checkpoint_manager import CheckpointManager


@dataclass
class ModelBundle:
    name: str
    model: object
    center: np.ndarray
    scale: np.ndarray
    threshold: float

    def score(self, values: np.ndarray) -> np.ndarray:
        data = np.asarray(values, dtype=np.float64)
        if data.ndim == 2:
            data = data[:, 0]
        if data.ndim != 1 or not np.isfinite(data).all():
            raise ValueError("inference telemetry must be a finite one-dimensional series")
        transformed = ((data[:, None] - self.center) / self.scale).reshape(-1)
        return self.model.score(transformed)

    def predict(self, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        scores = self.score(values)
        anomalies = np.isfinite(scores) & (scores > self.threshold)
        return scores, anomalies.astype(np.uint8)


def load_model_bundle(model_directory: str | Path) -> ModelBundle:
    directory = Path(model_directory)
    metadata_path = directory / "metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    name = metadata["model_name"]
    scaler = metadata["scaler"]
    center = np.asarray(scaler["center"], dtype=np.float64)
    scale = np.asarray(scaler["scale"], dtype=np.float64)
    if center.size != 1 or scale.size != 1 or scale[0] == 0:
        raise ValueError("unsupported or invalid persisted scaler")
    if name == "isolation_forest":
        model = IsolationForestDetector.load(str(directory / "model.joblib"))
    else:
        config = TrainingConfig(**metadata["config"])
        model = build_model(name, config=config)
        CheckpointManager(directory.parent).load_torch(directory / "best.pt", model)
    return ModelBundle(name, model, center, scale, float(metadata["threshold"]))
