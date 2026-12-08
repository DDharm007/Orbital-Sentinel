from __future__ import annotations

from ml.detection.event_grouping import group_events
from ml.evaluation.event_metrics import event_metrics
from ml.evaluation.point_metrics import point_metrics
from ml.evaluation.thresholds import static_predictions


def grouping_ablation(labels, scores, threshold: float, *, gaps=(0, 1, 3)) -> list[dict]:
    rows = []
    for gap in gaps:
        predictions = static_predictions(scores, threshold)
        rows.append({"max_gap": gap, "grouped_events": len(group_events(scores, predictions, max_gap=gap)),
                     "point_metrics": point_metrics(labels, scores, predictions),
                     "event_metrics": event_metrics(labels, scores, predictions, max_gap=gap)})
    return rows
