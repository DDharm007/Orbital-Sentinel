import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt

from ml.data.cache import cache_root
from ml.data.dataset_loader import TelemanomDataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot an acquired benchmark channel with labeled test intervals")
    parser.add_argument("channel")
    parser.add_argument("--root", default=str(cache_root()))
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    data = TelemanomDataset(args.root).load_channel(args.channel)
    output = Path(args.output or f"artifacts/eda/{data.channel_id}.png")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(14, 7), constrained_layout=True)
    axes[0].plot(data.train[:, 0], linewidth=.7, color="#197c80")
    axes[0].set(title=f"{data.spacecraft} {data.channel_id} · training telemetry", xlabel="Timestep", ylabel="Value")
    axes[1].plot(data.test[:, 0], linewidth=.7, color="#355f8a")
    for start, end in data.anomaly_sequences:
        axes[1].axvspan(start, end, color="#d06b50", alpha=.2)
    axes[1].set(title="Test telemetry and source-labeled intervals", xlabel="Timestep", ylabel="Value")
    fig.suptitle("NASA SMAP/MSL Telemanom benchmark · historical data")
    fig.savefig(output, dpi=150)
    plt.close(fig)
    print(output.resolve())


if __name__ == "__main__":
    main()
