from __future__ import annotations

import numpy as np


def static_predictions(scores: np.ndarray, threshold: float) -> np.ndarray:
    values = np.asarray(scores, dtype=float).reshape(-1)
    return (np.isfinite(values) & (values > threshold)).astype(np.uint8)


def causal_dynamic_predictions(validation_scores: np.ndarray, test_scores: np.ndarray, *, base_threshold: float,
                               quantile: float = .99, window: int = 512) -> tuple[np.ndarray, np.ndarray]:
    """Use a trailing score quantile; each test threshold sees only validation and prior test scores."""
    if not 0 < quantile < 1 or window < 2:
        raise ValueError("quantile must be in (0, 1) and window must be at least two")
    history = [float(value) for value in np.asarray(validation_scores, dtype=float).reshape(-1) if np.isfinite(value)]
    if not history:
        raise ValueError("finite validation scores are required for dynamic thresholding")
    values = np.asarray(test_scores, dtype=float).reshape(-1)
    thresholds = np.full(len(values), float(base_threshold), dtype=float)
    predictions = np.zeros(len(values), dtype=np.uint8)
    for index, score in enumerate(values):
        reference = np.asarray(history[-window:], dtype=float)
        threshold = max(float(base_threshold), float(np.quantile(reference, quantile)))
        thresholds[index] = threshold
        if np.isfinite(score) and score > threshold:
            predictions[index] = 1
        if np.isfinite(score):
            history.append(float(score))
    return predictions, thresholds
