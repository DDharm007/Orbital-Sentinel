import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.data.cache import cache_root
from ml.data.dataset_loader import TelemanomDataset
from ml.models.sequence import TrainingConfig
from ml.tracking import log_mlflow_run
from ml.training.trainer import train_channel_models


def main() -> None:
    parser = argparse.ArgumentParser(description="Train baseline and sequence anomaly detectors on one Telemanom channel")
    parser.add_argument("channel")
    parser.add_argument("--root", default=str(cache_root()))
    parser.add_argument("--output", default="artifacts/models")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--sequence-length", type=int, default=32)
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    dataset = TelemanomDataset(args.root)
    data = dataset.load_channel(args.channel)
    config = TrainingConfig(sequence_length=args.sequence_length, max_epochs=args.epochs, device=args.device)
    result = train_channel_models(data, Path(args.output) / data.channel_id, config=config)
    run_file = Path(args.output) / data.channel_id / "training-run.json"
    print(f"Training run: {run_file}")
    if log_mlflow_run(run_file):
        print("Run logged to MLflow")
    else:
        print("MLflow tracking not configured; local run manifest written")


if __name__ == "__main__":
    main()
