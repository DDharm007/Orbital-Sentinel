from __future__ import annotations

import numpy as np


def confusion_matrix(labels: np.ndarray, predictions: np.ndarray) -> dict[str, int]:
    truth = np.asarray(labels, dtype=np.uint8).reshape(-1)
    predicted = np.asarray(predictions, dtype=np.uint8).reshape(-1)
    if len(truth) != len(predicted):
        raise ValueError("labels and predictions must align")
    return {"tn": int(np.sum((truth == 0) & (predicted == 0)),),
            "fp": int(np.sum((truth == 0) & (predicted == 1))),
            "fn": int(np.sum((truth == 1) & (predicted == 0))),
            "tp": int(np.sum((truth == 1) & (predicted == 1)))}
