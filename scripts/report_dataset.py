import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.data.cache import cache_root
from ml.data.dataset_loader import TelemanomDataset
from ml.data.report import write_integrity_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Write source and downloaded-channel integrity/EDA summaries")
    parser.add_argument("--root", default=str(cache_root()))
    parser.add_argument("--output", default="artifacts/dataset-integrity.json")
    args = parser.parse_args()
    write_integrity_report(TelemanomDataset(args.root), args.output)
    print(Path(args.output).resolve())


if __name__ == "__main__":
    main()
