from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest

from ml.data.validation import as_feature_matrix


def extract_window_features(values: np.ndarray, windows: tuple[int, ...] = (8, 32)) -> np.ndarray:
    data = as_feature_matrix(values, name="telemetry")[:, 0]
    if np.isnan(data).any():
        raise ValueError("telemetry contains missing values")
    diff = np.diff(data, prepend=data[0])
    columns = [data, diff]
    for window in windows:
        if window <= 1:
            raise ValueError("feature windows must be greater than one")
        mean = np.empty_like(data)
        std = np.empty_like(data)
        for index in range(len(data)):
            segment = data[max(0, index - window + 1) : index + 1]
            mean[index] = np.mean(segment)
            std[index] = np.std(segment)
        columns.extend((mean, std))
    return np.column_stack(columns)


class IsolationForestDetector:
    name = "isolation_forest"

    def __init__(self, *, n_estimators: int = 200, max_samples: str | int = "auto", contamination: str | float = "auto", random_state: int = 42, windows: tuple[int, ...] = (8, 32)):
        self.estimator = IsolationForest(n_estimators=n_estimators, max_samples=max_samples,
                                         contamination=contamination, random_state=random_state, n_jobs=-1)
        self.windows = windows
        self.threshold: float | None = None

    def fit(self, train: np.ndarray, validation: np.ndarray | None = None, *, threshold_quantile: float = 0.99):
        features = extract_window_features(train, self.windows)
        self.estimator.fit(features)
        reference = extract_window_features(validation, self.windows) if validation is not None else features
        self.threshold = float(np.quantile(self._score_features(reference), threshold_quantile))
        return self

    def _score_features(self, features: np.ndarray) -> np.ndarray:
        return -self.estimator.decision_function(features)

    def score(self, values: np.ndarray) -> np.ndarray:
        return self._score_features(extract_window_features(values, self.windows))

    def predict(self, values: np.ndarray) -> np.ndarray:
        if self.threshold is None:
            raise RuntimeError("fit the detector before predicting")
        return (self.score(values) > self.threshold).astype(np.uint8)

    def save(self, path: str):
        import joblib
        joblib.dump({"model": self.estimator, "windows": self.windows, "threshold": self.threshold}, path)

    @classmethod
    def load(cls, path: str) -> "IsolationForestDetector":
        import joblib
        state = joblib.load(path)
        instance = cls(windows=tuple(state["windows"]))
        instance.estimator = state["model"]
        instance.threshold = state["threshold"]
        return instance
