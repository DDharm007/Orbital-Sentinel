# Orbital Sentinel

Research application for exploring NASA SMAP and MSL spacecraft telemetry anomaly detection benchmark data. The application is designed to make provenance, chronological evaluation, and the distinction between historical replay and live spacecraft telemetry explicit.

## Project status

Development proceeds in seven stages. The repository includes a benchmark data pipeline, model training and scoring workflows, and a research API for datasets, telemetry, anomaly events, training jobs, experiments, evaluations, and historical replay. Data, trained checkpoints, and evaluation outputs are local artifacts and are not bundled or claimed as measured performance unless a run records them.

## Development

Requirements: Python 3.11+, Node.js 20+, npm. Docker is optional for local development.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

The API health endpoint is `http://localhost:8000/api/v1/health`; interactive API documentation is at `/docs`. The Next.js frontend lives in `frontend/` and can be started with `npm install` followed by `npm run dev`.

### Acquire benchmark data

```powershell
pip install -r ml/requirements.txt
python scripts/download_dataset.py --channel A-1 --channel M-6
python scripts/report_dataset.py
python scripts/plot_channel.py A-1
pip install -r ml/requirements-tracking.txt
python scripts/train_models.py P-1 --epochs 50
python scripts/verify_checkpoints.py P-1
python scripts/evaluate_models.py P-1
```

The downloader uses a pinned Hugging Face dataset revision and writes the files and a provenance manifest under the ignored `data/` cache. See [dataset documentation](docs/dataset.md) for format, label alignment, and known source metadata conflicts. Omitting `--channel` downloads all available channels.

Training writes local checkpoints and a run manifest under ignored `artifacts/`; set `MLFLOW_TRACKING_URI` to log nested model runs to MLflow. See [model methodology](docs/models.md) for architectures, split policy, threshold calibration, and current limitations.

Evaluation writes held-out point and event metrics, threshold comparisons, ablations, and plots under ignored `artifacts/evaluation/`. The current P-1 pilot results and limitations are documented in [experiment results](docs/EXPERIMENT_RESULTS.md); they are not a dataset-wide performance claim.

Copy `.env.example` to `.env` and adjust connection settings for your environment. Do not commit secrets, datasets, model checkpoints, or evaluation outputs.

### Backend services

For the containerized API, copy `.env.example` to `.env`, then run `docker compose up --build`. Compose starts PostgreSQL, applies the Alembic schema migration, and starts the API. Mount benchmark data under `data/` before using dataset and inference endpoints. To use the API without Docker, configure `DATABASE_URL` for a local PostgreSQL instance or SQLite and run `alembic -c backend/alembic.ini upgrade head` before starting Uvicorn. See [backend API and persistence](docs/backend.md) for endpoint behavior and historical replay details.

## Scientific scope

Orbital Sentinel uses the anonymized NASA SMAP and MSL benchmark distributed with Telemanom. Channel identifiers do not expose enough information to diagnose real spacecraft component failures. Numerical metrics will only be shown when produced by a recorded evaluation run on identified data and model versions. Historical replay is not a connection to an operational spacecraft.

## Architecture

- `backend/`: FastAPI service and versioned API.
- `ml/`: data, preprocessing, models, detection, and evaluation.
- `frontend/`: Next.js mission-control interface.
- `configs/`: explicit runtime and experiment configuration.
- `tests/`: backend and ML tests.
- `docs/`: design and stage completion records.

The frontend includes mission overview, telemetry exploration, anomaly review, model training and checkpoint inspection, evaluation reports, historical replay, and system settings. See [frontend integration](docs/frontend.md) for API behavior and local checks.

## License and references

Dataset source: [Telemanom](https://github.com/khundman/telemanom), associated with Hundman et al., *Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding*, KDD 2018, [arXiv:1802.04431](https://arxiv.org/abs/1802.04431). Follow the dataset's original terms and citation requirements when acquiring it.
