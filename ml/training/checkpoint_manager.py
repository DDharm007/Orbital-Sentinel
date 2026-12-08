from __future__ import annotations

import json
from pathlib import Path

import torch


class CheckpointManager:
    def __init__(self, root: str | Path):
        self.root = Path(root)

    def save_torch(self, model, model_name: str, metadata: dict) -> tuple[Path, Path]:
        directory = self.root / model_name
        directory.mkdir(parents=True, exist_ok=True)
        checkpoint = directory / "best.pt"
        torch.save({"state_dict": model.network.state_dict(), "metadata": metadata}, checkpoint)
        sidecar = directory / "metadata.json"
        sidecar.write_text(json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        return checkpoint, sidecar

    def load_torch(self, checkpoint: str | Path, model):
        state = torch.load(checkpoint, map_location="cpu", weights_only=True)
        model.network.load_state_dict(state["state_dict"])
        return state.get("metadata", {})
