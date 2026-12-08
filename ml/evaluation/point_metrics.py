from __future__ import annotations

import numpy as np
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score


def point_metrics(labels: np.ndarray, scores: np.ndarray, predictions: np.ndarray) -> dict:
    truth = np.asarray(labels, dtype=np.uint8).reshape(-1)
    values = np.asarray(scores, dtype=float).reshape(-1)
    predicted = np.asarray(predictions, dtype=np.uint8).reshape(-1)
    if not (len(truth) == len(values) == len(predicted)):
        raise ValueError("labels, scores, and predictions must align by timestep")
    valid = np.isfinite(values)
    truth, values, predicted = truth[valid], values[valid], predicted[valid]
    tp = int(np.sum((truth == 1) & (predicted == 1)))
    fp = int(np.sum((truth == 0) & (predicted == 1)))
    fn = int(np.sum((truth == 1) & (predicted == 0)))
    tn = int(np.sum((truth == 0) & (predicted == 0)))
    return {
        "evaluated_points": int(len(truth)),
        "excluded_nonfinite_scores": int((~valid).sum()),
        "positive_points": int(truth.sum()),
        "predicted_positive_points": int(predicted.sum()),
        "precision": float(precision_score(truth, predicted, zero_division=0)),
        "recall": float(recall_score(truth, predicted, zero_division=0)),
        "f1": float(f1_score(truth, predicted, zero_division=0)),
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "roc_auc": float(roc_auc_score(truth, values)) if len(np.unique(truth)) == 2 else None,
        "pr_auc_average_precision": float(average_precision_score(truth, values)) if truth.any() else None,
    }
