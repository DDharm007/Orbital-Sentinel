import numpy as np
import pytest

from ml.detection.ensemble import calibrated_ensemble
from ml.detection.event_grouping import group_events
from ml.detection.severity import severity_from_ratio
from ml.detection.thresholding import apply_threshold, quantile_threshold


def test_threshold_and_grouping_align_to_timesteps():
    threshold = quantile_threshold(np.array([1., 2., 3., np.nan]), .25)
    scores = np.array([0., 2., 2.5, 0., 3., 0.])
    predictions = apply_threshold(scores, threshold)
    events = group_events(scores, predictions, max_gap=1)
    assert [(event.start, event.end, event.points) for event in events] == [(1, 4, 3)]
    assert severity_from_ratio(events[0].peak_score, threshold) in {"medium", "high"}


def test_ensemble_requires_explicit_validation_calibration():
    with pytest.raises(ValueError, match="explicit validation"):
        calibrated_ensemble({"lstm": np.array([1., 2.])}, {})
    scores = calibrated_ensemble({"a": np.array([1., 3.]), "b": np.array([10., 20.])},
                                {"a": (1., 1.), "b": (10., 10.)})
    assert np.allclose(scores, [0., 1.5])
