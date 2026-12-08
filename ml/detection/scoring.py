from __future__ import annotations

import numpy as np


def score_model(bundle, telemetry: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    values = np.asarray(telemetry, dtype=np.float64).reshape(-1)
    scores, predictions = bundle.predict(values)
    if scores.shape != values.shape or predictions.shape != values.shape:
        raise ValueError("model scores and predictions must align with input observations")
    return scores, predictions
