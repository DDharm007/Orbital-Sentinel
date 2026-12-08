import numpy as np

from ml.evaluation.event_metrics import event_metrics
from ml.evaluation.point_metrics import point_metrics
from ml.evaluation.thresholds import causal_dynamic_predictions


def test_point_metrics_exclude_forecast_warmup_and_report_confusion():
    result = point_metrics(np.array([0, 1, 1, 0]), np.array([np.nan, .8, .2, .9]), np.array([0, 1, 0, 1]))
    assert result["evaluated_points"] == 3
    assert result["excluded_nonfinite_scores"] == 1
    assert result["confusion_matrix"] == {"tn": 0, "fp": 1, "fn": 1, "tp": 1}
    assert result["precision"] == .5 and result["recall"] == .5


def test_event_metrics_match_once_and_count_false_alarms():
    result = event_metrics(np.array([0, 1, 1, 0, 0, 1, 1, 0]), np.arange(8.),
                           np.array([0, 1, 0, 1, 0, 0, 1, 0]))
    assert result["actual_events"] == 2
    assert result["predicted_events"] == 3
    assert result["matched_events"] == 2
    assert result["false_alarm_events"] == 1 and result["missed_events"] == 0


def test_dynamic_threshold_is_causal_and_floored_by_static_validation_threshold():
    predictions, thresholds = causal_dynamic_predictions(np.array([1., 2., 3.]), np.array([4., 2.4]),
                                                          base_threshold=2., quantile=.5, window=8)
    assert thresholds[0] == 2.
    assert thresholds[1] == 2.5
    assert predictions.tolist() == [1, 0]
