from __future__ import annotations

import numpy as np
from sklearn.metrics import precision_score, recall_score, f1_score

from ml.detection.event_grouping import group_events


def _runs(binary: np.ndarray) -> list[tuple[int, int]]:
    padded = np.pad(np.asarray(binary, dtype=np.uint8), (1, 1))
    changes = np.diff(padded.astype(np.int8))
    starts = np.flatnonzero(changes == 1)
    ends = np.flatnonzero(changes == -1) - 1
    return [(int(start), int(end)) for start, end in zip(starts, ends)]


def event_metrics(labels: np.ndarray, scores: np.ndarray, predictions: np.ndarray, *, max_gap: int = 0) -> dict:
    truth = np.asarray(labels, dtype=np.uint8).reshape(-1)
    values = np.asarray(scores, dtype=float).reshape(-1)
    predicted = np.asarray(predictions, dtype=np.uint8).reshape(-1)
    if not (len(truth) == len(values) == len(predicted)):
        raise ValueError("labels, scores, and predictions must align by timestep")
    valid_prediction = predicted.copy()
    valid_prediction[~np.isfinite(values)] = 0
    actual = _runs(truth)
    detected = [(event.start, event.end) for event in group_events(values, valid_prediction, max_gap=max_gap)]
    # One-to-one matching by any inclusive interval overlap; each event can match once.
    candidates = []
    for pred_index, (pred_start, pred_end) in enumerate(detected):
        for true_index, (true_start, true_end) in enumerate(actual):
            overlap = max(0, min(pred_end, true_end) - max(pred_start, true_start) + 1)
            if overlap:
                candidates.append((overlap, pred_index, true_index))
    matched_predictions, matched_truth = set(), set()
    for _, pred_index, true_index in sorted(candidates, reverse=True):
        if pred_index not in matched_predictions and true_index not in matched_truth:
            matched_predictions.add(pred_index)
            matched_truth.add(true_index)
    tp = len(matched_predictions)
    fp = len(detected) - tp
    fn = len(actual) - tp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"actual_events": len(actual), "predicted_events": len(detected), "matched_events": tp,
            "false_alarm_events": fp, "missed_events": fn, "precision": precision, "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
            "matching": "one-to-one inclusive interval overlap; any shared timestep is a match",
            "max_gap": max_gap}
