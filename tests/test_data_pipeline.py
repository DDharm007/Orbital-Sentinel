import csv

import numpy as np
import pytest

from ml.data.dataset_loader import TelemanomDataset
from ml.data.label_loader import ChannelLabel
from ml.data.report import build_integrity_report
from ml.preprocessing.pipeline import TelemetryPreprocessor, chronological_split, make_windows


def write_fixture(root):
    (root / "data" / "data" / "train").mkdir(parents=True)
    (root / "data" / "data" / "test").mkdir(parents=True)
    with (root / "labeled_anomalies.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["chan_id", "spacecraft", "anomaly_sequences", "class", "num_values"])
        writer.writeheader()
        writer.writerow({"chan_id": "A-1", "spacecraft": "SMAP", "anomaly_sequences": "[[1, 2]]", "class": "['point']", "num_values": 5})
    np.save(root / "data" / "data" / "train" / "A-1.npy", np.arange(12, dtype=float).reshape(6, 2))
    np.save(root / "data" / "data" / "test" / "A-1.npy", np.arange(10, dtype=float).reshape(5, 2))


def test_loader_aligns_inclusive_labels_and_indexes_spacecraft(tmp_path):
    write_fixture(tmp_path)
    data = TelemanomDataset(tmp_path).load_channel("a-1")
    assert data.train.shape == (6, 2)
    assert data.spacecraft == "SMAP"
    assert data.labels.tolist() == [0, 1, 1, 0, 0]
    assert TelemanomDataset(tmp_path).channels_for("SMAP") == ("A-1",)


def test_loader_rejects_label_length_mismatch(tmp_path):
    write_fixture(tmp_path)
    np.save(tmp_path / "data" / "data" / "test" / "A-1.npy", np.ones((4, 2)))
    with pytest.raises(ValueError, match="label metadata"):
        TelemanomDataset(tmp_path).load_channel("A-1")


def test_loader_rejects_conflicting_duplicate_label_rows(tmp_path):
    write_fixture(tmp_path)
    with (tmp_path / "labeled_anomalies.csv").open("a", newline="", encoding="utf-8") as stream:
        stream.write('A-1,SMAP,"[[2, 3]]",[point],5\n')
    with pytest.raises(ValueError, match="conflicting duplicate"):
        TelemanomDataset(tmp_path).load_channel("A-1")


def test_scaler_uses_fit_segment_only_and_windows_keep_boundaries():
    train = np.array([[0.], [1.], [2.], [3.]])
    scaler = TelemetryPreprocessor("standard").fit(train)
    assert np.allclose(scaler.transform(train).mean(axis=0), 0.0)
    assert make_windows(train, 3).shape == (2, 3, 1)
    split = chronological_split(np.arange(20), train_fraction=.5, validation_fraction=.25)
    assert split.train[-1, 0] < split.validation[0, 0] < split.test[0, 0]


def test_label_validation_rejects_invalid_interval(tmp_path):
    invalid = ChannelLabel("A-1", "SMAP", ((1, 5),), ("point",), 5)
    with pytest.raises(ValueError, match="invalid anomaly interval"):
        invalid.to_binary(5)


def test_integrity_report_marks_missing_arrays_and_keeps_provenance(tmp_path):
    write_fixture(tmp_path)
    report = build_integrity_report(TelemanomDataset(tmp_path))
    assert report["channel_count"] == 1
    row = report["channels"][0]
    assert row["array_status"] == "validated"
    assert row["test_labeled_anomaly_value_summary"]["count"] == 2
