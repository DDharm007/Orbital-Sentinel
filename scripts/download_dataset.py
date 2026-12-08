import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.data.downloader import download_dataset
from ml.data.cache import cache_root


def main() -> None:
    parser = argparse.ArgumentParser(description="Download NASA SMAP/MSL Telemanom channel data")
    parser.add_argument("--channel", action="append", dest="channels", help="Channel ID (repeatable); defaults to all")
    parser.add_argument("--root", default=str(cache_root()), help="Local cache directory (ignored by Git)")
    args = parser.parse_args()
    print(download_dataset(args.root, channel_ids=args.channels))


if __name__ == "__main__":
    main()
