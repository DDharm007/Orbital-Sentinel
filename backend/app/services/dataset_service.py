from __future__ import annotations

import json
from pathlib import Path

from backend.app.core.config import get_settings
from ml.data.dataset_loader import TelemanomDataset


def dataset_root() -> Path:
    return Path(get_settings().data_root).expanduser().resolve()


def artifact_root() -> Path:
    return Path(get_settings().artifact_root).expanduser().resolve()


def load_registry() -> TelemanomDataset:
    return TelemanomDataset(dataset_root())


def channel_paths(channel_id: str) -> tuple[Path | None, Path | None]:
    root = dataset_root()
    channel = channel_id.upper()
    paths = []
    for split in ("train", "test"):
        candidates = (root / "data" / "data" / split / f"{channel}.npy", root / "data" / split / f"{channel}.npy", root / split / f"{channel}.npy")
        paths.append(next((path for path in candidates if path.is_file()), None))
    return paths[0], paths[1]


def dataset_summary() -> dict:
    root = dataset_root()
    if not root.is_dir():
        return {"dataset_id": "telemanom-smap-msl", "source": "NASA SMAP/MSL Telemanom benchmark",
                "revision": None, "configured": False, "label_rows": 0, "unique_channels": 0,
                "downloaded_channels": 0, "ambiguous_channels": []}
    registry = load_registry()
    manifest_path = root / "provenance.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    downloaded = sum(1 for channel in registry.channels if all(channel_paths(channel)))
    return {"dataset_id": "telemanom-smap-msl", "source": manifest.get("repository", "NASA SMAP/MSL Telemanom benchmark"),
            "revision": manifest.get("revision"), "configured": True, "label_rows": sum(map(len, registry.labels.values())),
            "unique_channels": len(registry.channels), "downloaded_channels": downloaded,
            "ambiguous_channels": [channel for channel, entries in registry.labels.items() if len(entries) > 1]}


def list_channels(spacecraft: str | None = None) -> list[dict]:
    registry = load_registry()
    spacecraft = spacecraft.upper() if spacecraft else None
    if spacecraft and spacecraft not in {"SMAP", "MSL"}:
        raise ValueError("spacecraft must be SMAP or MSL")
    output = []
    for channel in registry.channels:
        entries = registry.labels[channel]
        label = entries[0]
        if spacecraft and label.spacecraft != spacecraft:
            continue
        train, test = channel_paths(channel)
        output.append({"channel_id": channel, "spacecraft": label.spacecraft,
                       "label_status": "ambiguous" if len(entries) > 1 else "valid",
                       "train_available": train is not None, "test_available": test is not None,
                       "test_values": label.num_values, "anomaly_sequences": len(label.sequences) if len(entries) == 1 else None})
    return output
