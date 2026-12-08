from __future__ import annotations

import numpy as np


def as_feature_matrix(values: np.ndarray, *, name: str = "values") -> np.ndarray:
    array = np.asarray(values)
    if array.ndim == 1:
        array = array[:, None]
    if array.ndim != 2 or array.shape[0] == 0 or array.shape[1] == 0:
        raise ValueError(f"{name} must be a non-empty 1D or 2D array")
    if not np.issubdtype(array.dtype, np.number):
        raise ValueError(f"{name} must contain numeric values")
    if np.isinf(array).any():
        raise ValueError(f"{name} contains infinite values")
    return array.astype(np.float64, copy=False)


def validate_channel_id(channel_id: str) -> str:
    channel = channel_id.strip().upper()
    if not channel or not all(part.isalnum() for part in channel.split("-")) or channel.count("-") != 1:
        raise ValueError(f"Invalid channel id: {channel_id!r}")
    return channel
