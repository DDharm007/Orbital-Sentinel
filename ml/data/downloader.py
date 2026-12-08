from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from ml.data.validation import validate_channel_id

REPOSITORY_ID = "appleparan/telemanom"
DATASET_REVISION = "main"


def download_dataset(root: str | Path, *, channel_ids: list[str] | None = None) -> Path:
    """Download benchmark source files to an external cache; never commits them."""
    try:
        from huggingface_hub import HfApi, hf_hub_download
    except ImportError as error:
        raise RuntimeError("Install huggingface-hub to acquire benchmark data") from error
    target = Path(root).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)
    channels = [validate_channel_id(value) for value in channel_ids] if channel_ids else None
    api = HfApi()
    revision = api.dataset_info(REPOSITORY_ID, revision=DATASET_REVISION).sha
    files = ["labeled_anomalies.csv"]
    selected = channels
    if selected is None:
        # The canonical label index is small and lists all 82 supported channels.
        temp = hf_hub_download(REPOSITORY_ID, "labeled_anomalies.csv", repo_type="dataset", revision=revision, cache_dir=target / ".hub")
        import csv
        with open(temp, encoding="utf-8", newline="") as stream:
            selected = [row["chan_id"] for row in csv.DictReader(stream)]
    for channel in selected:
        files.extend((f"data/data/train/{channel}.npy", f"data/data/test/{channel}.npy"))
    for filename in files:
        path = Path(hf_hub_download(REPOSITORY_ID, filename, repo_type="dataset", revision=revision, cache_dir=target / ".hub"))
        destination = target / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path != destination:
            import shutil
            shutil.copy2(path, destination)
    manifest_path = target / "provenance.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {}
    all_files = sorted(set(previous.get("files", [])) | set(files))
    manifest = {"repository": REPOSITORY_ID, "revision": revision, "files": all_files,
                "downloaded_at_utc": datetime.now(timezone.utc).isoformat()}
    (target / "provenance.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return target
