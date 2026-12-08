from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class EventRange:
    start: int
    end: int
    peak_score: float
    mean_score: float
    points: int


def group_events(scores: np.ndarray, predictions: np.ndarray | None = None, *, max_gap: int = 0) -> list[EventRange]:
    values = np.asarray(scores, dtype=float).reshape(-1)
    labels = np.isfinite(values) & (values > 0) if predictions is None else np.asarray(predictions, dtype=bool).reshape(-1)
    if len(values) != len(labels):
        raise ValueError("scores and predictions must be the same length")
    if max_gap < 0:
        raise ValueError("max_gap must be non-negative")
    indices = np.flatnonzero(labels & np.isfinite(values))
    if not len(indices):
        return []
    groups: list[list[int]] = [[int(indices[0])]]
    for index in indices[1:]:
        if int(index) - groups[-1][-1] <= max_gap + 1:
            groups[-1].append(int(index))
        else:
            groups.append([int(index)])
    return [EventRange(start=group[0], end=group[-1], peak_score=float(np.max(values[group])),
                       mean_score=float(np.mean(values[group])), points=len(group)) for group in groups]
