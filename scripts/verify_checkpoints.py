import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from ml.data.cache import cache_root
from ml.data.dataset_loader import TelemanomDataset
from ml.inference.model_loader import load_model_bundle
from ml.models.model_registry import model_names


def main() -> None:
    parser = argparse.ArgumentParser(description="Reload trained checkpoints and run inference on held-out channel samples")
    parser.add_argument("channel")
    parser.add_argument("--root", default=str(cache_root()))
    parser.add_argument("--models", default="artifacts/models")
    args = parser.parse_args()
    channel = TelemanomDataset(args.root).load_channel(args.channel)
    records = {}
    for name in model_names():
        bundle = load_model_bundle(Path(args.models) / channel.channel_id / name)
        scores, predictions = bundle.predict(channel.test[:, 0])
        finite = np.isfinite(scores)
        if not finite.any() or not np.isin(predictions, [0, 1]).all():
            raise RuntimeError(f"{name}: invalid inference output")
        records[name] = {"finite_scores": int(finite.sum()), "anomaly_predictions": int(predictions.sum()),
                         "threshold": bundle.threshold}
    output = Path(args.models) / channel.channel_id / "checkpoint-verification.json"
    output.write_text(json.dumps({"channel_id": channel.channel_id, "models": records}, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
