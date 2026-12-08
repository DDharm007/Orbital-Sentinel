from __future__ import annotations

import ast
import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ml.data.validation import validate_channel_id


@dataclass(frozen=True)
class ChannelLabel:
    channel_id: str
    spacecraft: str
    sequences: tuple[tuple[int, int], ...]
    classes: tuple[str, ...]
    num_values: int

    def to_binary(self, length: int) -> np.ndarray:
        if length != self.num_values:
            raise ValueError(f"{self.channel_id}: label metadata says {self.num_values} values, got {length}")
        labels = np.zeros(length, dtype=np.uint8)
        for start, end in self.sequences:
            if start < 0 or end < start or end >= length:
                raise ValueError(f"{self.channel_id}: invalid anomaly interval [{start}, {end}] for length {length}")
            labels[start : end + 1] = 1  # Telemanom intervals use inclusive endpoints.
        return labels


def load_labels(path: str | Path) -> dict[str, tuple[ChannelLabel, ...]]:
    rows: dict[str, list[ChannelLabel]] = {}
    with Path(path).open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            channel = validate_channel_id(row["chan_id"])
            try:
                raw_sequences = ast.literal_eval(row["anomaly_sequences"] or "[]")
                class_field = (row["class"] or "[]").strip()
                try:
                    raw_classes = ast.literal_eval(class_field)
                except (ValueError, SyntaxError):
                    # The published CSV also contains unquoted enum values such as
                    # [contextual, contextual], which are not Python literals.
                    if not (class_field.startswith("[") and class_field.endswith("]")):
                        raise
                    raw_classes = [value.strip().strip("'\"") for value in class_field[1:-1].split(",") if value.strip()]
                sequences = tuple((int(start), int(end)) for start, end in raw_sequences)
                classes = tuple(str(value) for value in raw_classes)
                num_values = int(row["num_values"])
            except (ValueError, SyntaxError, TypeError) as error:
                raise ValueError(f"Malformed label row for {channel}") from error
            if len(classes) != len(sequences):
                raise ValueError(f"{channel}: anomaly class count does not match interval count")
            if any(value.lower() not in {"point", "contextual"} for value in classes):
                raise ValueError(f"{channel}: unknown anomaly class")
            spacecraft = row["spacecraft"].strip().upper()
            if spacecraft not in {"SMAP", "MSL"} or num_values <= 0:
                raise ValueError(f"{channel}: invalid spacecraft or test length")
            entry = ChannelLabel(channel, spacecraft, sequences, classes, num_values)
            if entry not in rows.setdefault(channel, []):
                rows[channel].append(entry)
    if not rows:
        raise ValueError("No channel labels found")
    # Multiple conflicting rows are retained so the loader can flag that channel
    # without making all the unambiguous channels unusable.
    return {channel: tuple(entries) for channel, entries in rows.items()}
