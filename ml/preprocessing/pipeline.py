from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.preprocessing import RobustScaler, StandardScaler

from ml.data.validation import as_feature_matrix


@dataclass(frozen=True)
class ChronologicalSplit:
    train: np.ndarray
    validation: np.ndarray
    test: np.ndarray


def chronological_split(values: np.ndarray, *, train_fraction: float = 0.7, validation_fraction: float = 0.15) -> ChronologicalSplit:
    data = as_feature_matrix(values)
    if not 0 < train_fraction < 1 or not 0 < validation_fraction < 1 or train_fraction + validation_fraction >= 1:
        raise ValueError("fractions must be positive and leave a non-empty test split")
    train_end = int(len(data) * train_fraction)
    validation_end = train_end + int(len(data) * validation_fraction)
    if train_end == 0 or validation_end >= len(data):
        raise ValueError("not enough observations for requested chronological split")
    return ChronologicalSplit(data[:train_end], data[train_end:validation_end], data[validation_end:])


class TelemetryPreprocessor:
    def __init__(self, scaling: str = "robust"):
        if scaling not in {"robust", "standard", "none"}:
            raise ValueError("scaling must be robust, standard, or none")
        self.scaling = scaling
        self.scaler = RobustScaler() if scaling == "robust" else StandardScaler() if scaling == "standard" else None

    def fit(self, train: np.ndarray) -> "TelemetryPreprocessor":
        values = as_feature_matrix(train, name="training values")
        if np.isnan(values).any():
            raise ValueError("training data has missing values; impute explicitly before fitting")
        if self.scaler is not None:
            self.scaler.fit(values)
        return self

    def transform(self, values: np.ndarray) -> np.ndarray:
        data = as_feature_matrix(values)
        if np.isnan(data).any():
            raise ValueError("data has missing values; impute explicitly before transforming")
        return self.scaler.transform(data) if self.scaler is not None else data.copy()


def make_windows(values: np.ndarray, sequence_length: int, *, stride: int = 1) -> np.ndarray:
    data = as_feature_matrix(values)
    if sequence_length <= 0 or stride <= 0:
        raise ValueError("sequence_length and stride must be positive")
    if len(data) < sequence_length:
        return np.empty((0, sequence_length, data.shape[1]), dtype=data.dtype)
    starts = range(0, len(data) - sequence_length + 1, stride)
    return np.stack([data[start : start + sequence_length] for start in starts])


def forward_fill_missing(values: np.ndarray) -> np.ndarray:
    data = as_feature_matrix(values).copy()
    for col in range(data.shape[1]):
        missing = np.isnan(data[:, col])
        valid = np.flatnonzero(~missing)
        if not len(valid):
            raise ValueError(f"feature {col} contains only missing values")
        first = valid[0]
        data[:first, col] = data[first, col]
        for i in range(first + 1, len(data)):
            if np.isnan(data[i, col]):
                data[i, col] = data[i - 1, col]
    return data
