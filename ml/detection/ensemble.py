from __future__ import annotations

import numpy as np


def calibrated_ensemble(score_vectors: dict[str, np.ndarray], normalizers: dict[str, tuple[float, float]]) -> np.ndarray:
    """Combine scores only after callers supply validation-derived mean/std per model."""
    if not score_vectors or set(score_vectors) != set(normalizers):
        raise ValueError("every model score needs an explicit validation calibration")
    arrays = {name: np.asarray(scores, dtype=float).reshape(-1) for name, scores in score_vectors.items()}
    lengths = {len(value) for value in arrays.values()}
    if len(lengths) != 1:
        raise ValueError("model score vectors must align before combining")
    calibrated = []
    for name, scores in arrays.items():
        mean, std = normalizers[name]
        if not np.isfinite(mean) or not np.isfinite(std) or std <= 0:
            raise ValueError(f"invalid calibration for {name}")
        calibrated.append((scores - mean) / std)
    with np.errstate(invalid="ignore"):
        return np.nanmean(np.stack(calibrated), axis=0)
