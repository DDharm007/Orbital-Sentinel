from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ml.data.dataset_loader import TelemanomDataset


def build_integrity_report(dataset: TelemanomDataset, *, verify_arrays: bool = True) -> dict:
    channels = []
    for channel_id in dataset.channels:
        entries = dataset.labels[channel_id]
        if len(entries) != 1:
            channels.append({"channel_id": channel_id, "label_status": "ambiguous_duplicate_rows",
                             "candidate_intervals": [[list(interval) for interval in item.sequences] for item in entries]})
            continue
        item = entries[0]
        row = {"channel_id": channel_id, "spacecraft": item.spacecraft,
               "expected_test_values": item.num_values, "anomaly_sequences": len(item.sequences),
               "anomaly_timesteps_inclusive": sum(end - start + 1 for start, end in item.sequences)}
        if verify_arrays:
            try:
                loaded = dataset.load_channel(channel_id)
            except FileNotFoundError:
                row["array_status"] = "not_downloaded"
            else:
                train, test = loaded.train[:, 0], loaded.test[:, 0]
                normal_test, anomaly_test = test[loaded.labels == 0], test[loaded.labels == 1]
                row.update({"array_status": "validated", "train_shape": list(loaded.train.shape),
                            "test_shape": list(loaded.test.shape), "missing_train": int(np.isnan(loaded.train).sum()),
                            "missing_test": int(np.isnan(loaded.test).sum()),
                            "train_value_summary": _summary(train), "test_nominal_value_summary": _summary(normal_test),
                            "test_labeled_anomaly_value_summary": _summary(anomaly_test)})
        channels.append(row)
    return {"dataset": "NASA SMAP/MSL Telemanom", "channels": channels,
            "channel_count": len(channels), "verify_arrays": verify_arrays}


def write_integrity_report(dataset: TelemanomDataset, output: str | Path, *, verify_arrays: bool = True) -> None:
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(json.dumps(build_integrity_report(dataset, verify_arrays=verify_arrays), indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _summary(values: np.ndarray) -> dict:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    return {"count": int(len(values)), "min": float(np.min(values)), "median": float(np.median(values)),
            "mean": float(np.mean(values)), "max": float(np.max(values))}
