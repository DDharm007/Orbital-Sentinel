from __future__ import annotations

from typing import Protocol

import numpy as np


class AnomalyModel(Protocol):
    name: str

    def fit(self, train: np.ndarray, validation: np.ndarray | None = None, **kwargs): ...
    def score(self, values: np.ndarray) -> np.ndarray: ...
