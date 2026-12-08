from __future__ import annotations

import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn
import torch

from ml.data.dataset_loader import ChannelData
from ml.models.isolation_forest import IsolationForestDetector
from ml.models.model_registry import build_model, model_names
from ml.models.sequence import TrainingConfig
from ml.preprocessing.pipeline import TelemetryPreprocessor
from ml.training.checkpoint_manager import CheckpointManager


def train_channel_models(data: ChannelData, output_root: str | Path, *, config: TrainingConfig | None = None) -> dict:
    config = config or TrainingConfig()
    output_root = Path(output_root)
    output_root.mkdir(parents=True, exist_ok=True)
    raw_train = data.train[:, :1]
    split_index = int(len(raw_train) * .85)
    if split_index <= config.sequence_length or len(raw_train) - split_index <= config.sequence_length:
        raise ValueError("training split is too short for configured sequence length")
    scaler = TelemetryPreprocessor("robust").fit(raw_train[:split_index])
    train = scaler.transform(raw_train[:split_index]).reshape(-1)
    validation = scaler.transform(raw_train[split_index:]).reshape(-1)
    test = scaler.transform(data.test[:, :1]).reshape(-1)
    scaler_state = {"center": scaler.scaler.center_.tolist(), "scale": scaler.scaler.scale_.tolist(), "method": "robust"}
    manager = CheckpointManager(output_root)
    results = {"channel_id": data.channel_id, "spacecraft": data.spacecraft, "created_at_utc": datetime.now(timezone.utc).isoformat(),
               "data_shapes": {"train": list(data.train.shape), "test": list(data.test.shape)},
               "split": {"model_train_values": len(train), "validation_values": len(validation), "test_values": len(test)},
               "scaler": scaler_state, "versions": {"python": platform.python_version(), "numpy": np.__version__,
                                                       "scikit_learn": sklearn.__version__, "torch": torch.__version__}, "models": {}}
    for name in model_names():
        if name == "isolation_forest":
            model = IsolationForestDetector()
            model.fit(train, validation)
            scores = model.score(validation)
            metadata = {"model_name": name, "threshold": model.threshold, "threshold_quantile": .99,
                        "train_values": len(train), "validation_values": len(validation),
                        "test_values": len(test), "validation_score_mean": float(np.mean(scores)),
                        "validation_score_std": float(np.std(scores)), "scaler": scaler_state}
            model_path = output_root / name / "model.joblib"
            model_path.parent.mkdir(parents=True, exist_ok=True)
            model.save(str(model_path))
            (model_path.parent / "metadata.json").write_text(json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8")
            results["models"][name] = {**metadata, "checkpoint": str(model_path)}
            continue
        model = build_model(name, config=config)
        checkpoint = output_root / name / "best.pt"
        checkpoint.parent.mkdir(parents=True, exist_ok=True)
        model.fit(train, validation, checkpoint_path=str(checkpoint))
        train_result = model.training_result
        validation_scores = model.score(validation)
        threshold = float(np.nanquantile(validation_scores, .99))
        metadata = {"model_name": name, "config": config.__dict__, "threshold": threshold,
                    "threshold_quantile": .99, "best_epoch": train_result.best_epoch,
                    "best_validation_loss": train_result.best_validation_loss,
                    "train_loss": train_result.train_loss, "validation_loss": train_result.validation_loss,
                    "stopped_early": train_result.stopped_early, "scaler": scaler_state}
        checkpoint, _ = manager.save_torch(model, name, metadata)
        results["models"][name] = {**metadata, "checkpoint": str(checkpoint)}
    run_file = output_root / "training-run.json"
    run_file.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return results
