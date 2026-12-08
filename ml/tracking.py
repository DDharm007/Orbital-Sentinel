from __future__ import annotations

import os
from pathlib import Path


def log_mlflow_run(run_file: str | Path, *, experiment_name: str = "orbital-sentinel") -> bool:
    """Log a completed local run when MLflow is installed and configured."""
    tracking_uri = os.environ.get("MLFLOW_TRACKING_URI")
    if not tracking_uri:
        return False
    try:
        import json
        import mlflow
    except ImportError:
        return False
    run_data = json.loads(Path(run_file).read_text(encoding="utf-8"))
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name=f"{run_data['channel_id']}-comparison"):
        mlflow.log_param("channel_id", run_data["channel_id"])
        mlflow.log_param("spacecraft", run_data["spacecraft"])
        mlflow.log_param("dataset_train_shape", str(run_data["data_shapes"]["train"]))
        for model_name, model in run_data["models"].items():
            with mlflow.start_run(run_name=model_name, nested=True):
                mlflow.log_params({"model": model_name, "threshold_quantile": model["threshold_quantile"]})
                for metric in ("best_validation_loss", "validation_score_mean", "validation_score_std"):
                    if metric in model:
                        mlflow.log_metric(metric, float(model[metric]))
                mlflow.log_artifact(str(run_file))
    return True
