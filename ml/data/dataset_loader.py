from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ml.data.label_loader import ChannelLabel, load_labels
from ml.data.validation import as_feature_matrix, validate_channel_id


@dataclass(frozen=True)
class ChannelData:
    channel_id: str
    spacecraft: str
    train: np.ndarray
    test: np.ndarray
    labels: np.ndarray
    anomaly_sequences: tuple[tuple[int, int], ...]


class TelemanomDataset:
    """Load the original Telemanom .npy layout from a local dataset cache."""

    def __init__(self, root: str | Path):
        self.root = Path(root).expanduser().resolve()
        label_path = self._find_label_file()
        self.labels: dict[str, ChannelLabel] = load_labels(label_path)

    def _find_label_file(self) -> Path:
        candidates = [self.root / "labeled_anomalies.csv", self.root / "data" / "labeled_anomalies.csv"]
        for candidate in candidates:
            if candidate.is_file():
                return candidate
        raise FileNotFoundError(f"labeled_anomalies.csv not found below {self.root}")

    @property
    def channels(self) -> tuple[str, ...]:
        return tuple(sorted(self.labels))

    def channels_for(self, spacecraft: str) -> tuple[str, ...]:
        spacecraft = spacecraft.upper()
        if spacecraft not in {"SMAP", "MSL"}:
            raise ValueError("spacecraft must be SMAP or MSL")
        return tuple(channel for channel in self.channels if self.labels[channel][0].spacecraft == spacecraft)

    def _find_array(self, split: str, channel_id: str) -> Path:
        if split not in {"train", "test"}:
            raise ValueError("split must be train or test")
        channel = validate_channel_id(channel_id)
        candidates = [
            self.root / "data" / "data" / split / f"{channel}.npy",
            self.root / "data" / split / f"{channel}.npy",
            self.root / split / f"{channel}.npy",
        ]
        for path in candidates:
            if path.is_file():
                return path
        raise FileNotFoundError(f"No {split} array found for {channel} under {self.root}")

    def load_channel(self, channel_id: str) -> ChannelData:
        channel = validate_channel_id(channel_id)
        if channel not in self.labels:
            raise KeyError(f"Unknown channel {channel}; available channels: {len(self.labels)}")
        train = as_feature_matrix(np.load(self._find_array("train", channel), allow_pickle=False), name="train")
        test = as_feature_matrix(np.load(self._find_array("test", channel), allow_pickle=False), name="test")
        if train.shape[1] != test.shape[1]:
            raise ValueError(f"{channel}: train/test feature dimensions differ")
        entries = self.labels[channel]
        if len(entries) != 1:
            raise ValueError(f"{channel}: conflicting duplicate anomaly label rows; resolve source metadata before evaluation")
        metadata = entries[0]
        binary_labels = metadata.to_binary(test.shape[0])
        return ChannelData(channel, metadata.spacecraft, train, test, binary_labels, metadata.sequences)
