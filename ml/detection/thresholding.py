from __future__ import annotations

import numpy as np


def quantile_threshold(normal_scores: np.ndarray, quantile: float = .99) -> float:
    values = np.asarray(normal_scores, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        raise ValueError("at least one finite normal validation score is required")
    if not 0 < quantile < 1:
        raise ValueError("quantile must lie between zero and one")
    return float(np.quantile(values, quantile))


def apply_threshold(scores: np.ndarray, threshold: float) -> np.ndarray:
    values = np.asarray(scores, dtype=float)
    return (np.isfinite(values) & (values > threshold)).astype(np.uint8)
