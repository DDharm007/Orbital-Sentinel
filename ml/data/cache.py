from pathlib import Path
import os


def cache_root() -> Path:
    return Path(os.environ.get("ORBITAL_DATA_ROOT", "./data")).expanduser().resolve()
