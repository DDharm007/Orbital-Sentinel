# Orbital Sentinel

![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-cc9f58)
[![CI](https://github.com/DDharm007/Orbital-Sentinel/actions/workflows/ci.yml/badge.svg)](https://github.com/DDharm007/Orbital-Sentinel/actions/workflows/ci.yml)

**A telemetry research application for exploring NASA SMAP and MSL anomaly-detection benchmark data.** Orbital Sentinel combines a reproducible data pipeline, four anomaly detectors, a FastAPI research API, persisted events, model evaluation, and a mission-control interface.

> Orbital Sentinel analyzes anonymized historical benchmark data. It does not connect to a spacecraft or diagnose real spacecraft component failures.

## Screenshots

These screenshots show the application using the P-1 Telemanom benchmark data and locally recorded model/evaluation outputs.

<table>
  <tr>
    <td><img src="docs/screenshots/01-mission-overview.png" alt="Mission overview with telemetry, checkpoint and evaluation summaries" width="100%"><p><strong>Mission overview</strong><br>Dataset status, telemetry, recorded events, checkpoint availability, and held-out results.</p></td>
    <td><img src="docs/screenshots/02-telemetry-explorer.png" alt="Telemetry explorer with channel, split, checkpoint overlay and sample chart" width="100%"><p><strong>Telemetry explorer</strong><br>Browse a channel and split, page through samples, and overlay checkpoint scores.</p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/03-anomaly-intelligence.png" alt="Anomaly intelligence scan controls and persisted event table" width="100%"><p><strong>Anomaly intelligence</strong><br>Run a selected checkpoint and inspect persisted anomaly events and explanations.</p></td>
    <td><img src="docs/screenshots/04-model-laboratory.png" alt="Model laboratory showing four checkpoints, held-out metrics and loss curves" width="100%"><p><strong>Model laboratory</strong><br>Inspect four model families, validation thresholds, held-out metrics, and training histories.</p></td>
  </tr>
  <tr>
    <td><img src="docs/screenshots/05-research-evaluation.png" alt="Research and evaluation comparison table for P-1" width="100%"><p><strong>Research &amp; evaluation</strong><br>Compare report-backed point metrics, false alarms, confusion counts, and runtime.</p></td>
    <td><img src="docs/screenshots/06-historical-replay.png" alt="Historical replay with live WebSocket stream and playback controls" width="100%"><p><strong>Historical replay</strong><br>Stream stored benchmark samples and control playback speed, pause, resume, and stop.</p></td>
  </tr>
</table>

## What the application does

1. **Loads benchmark data.** The data pipeline fetches pinned Telemanom SMAP/MSL files into a local cache, validates channel arrays and label intervals, and records provenance. Large datasets are not committed to Git.
2. **Trains anomaly detectors.** The model pipeline trains an Isolation Forest, LSTM forecaster, LSTM autoencoder, and GRU forecaster on chronological training data. Checkpoints and metadata are stored under `artifacts/models/`.
3. **Scores telemetry.** The inference service returns historical telemetry, optional model scores, and predictions. Forecast warmup values remain unscored where a full input sequence is unavailable.
4. **Groups and explains detections.** Flagged timesteps are grouped into events with a score-based severity and a descriptive explanation. Events are stored in the configured database.
5. **Evaluates research runs.** The evaluation pipeline writes point and event metrics, confusion counts, threshold comparisons, ablations, curves, runtime observations, and provenance to local report artifacts.
6. **Serves a research API.** FastAPI exposes dataset, channel, telemetry, model, training, anomaly, evaluation, experiment, and replay routes under `/api/v1`.
7. **Presents mission control.** The Next.js interface offers Mission overview, Telemetry explorer, Anomaly intelligence, Model laboratory, Research & evaluation, Historical replay, and System settings. Scientific values come from API results and recorded reports, not UI mock metrics.

```mermaid
flowchart LR
  A[Telemanom SMAP / MSL] --> B[Download, validate, cache]
  B --> C[Chronological train / validation / test]
  C --> D[Four model families]
  D --> E[Scores and grouped events]
  E --> F[FastAPI]
  F --> G[(SQLite or PostgreSQL)]
  F --> H[Next.js mission control]
  D --> I[Held-out evaluation reports]
  I --> F
```

## Screens and workflows

| Screen | What it does |
| --- | --- |
| Mission overview | Summarizes configured channels, persisted detections, available checkpoints, telemetry, and evaluation results. |
| Telemetry explorer | Filters by channel and train/test split, pages through values, shows published test labels, and overlays checkpoint scores. |
| Anomaly intelligence | Runs an available checkpoint and shows persisted event ranges, scores, severity, and explanation. |
| Model laboratory | Shows checkpoint state, threshold, report-backed held-out metrics, saved loss curves, recent experiments, and training-job status. |
| Research & evaluation | Shows the evaluation report, model comparison, confusion counts, runtime, and label/threshold protocol. |
| Historical replay | Streams stored samples over WebSocket with speed, pause, resume, and stop controls. |
| System settings | Reports API readiness and dataset provenance; saves the selected default model and panel density in browser storage. |

## Technology

- **Frontend:** Next.js 15, React 19, TypeScript, Tailwind CSS 4.
- **API and persistence:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic, SQLite for local use or PostgreSQL 16 through Docker Compose.
- **Machine learning:** PyTorch, scikit-learn, NumPy, Pandas, SciPy.
- **Research outputs:** JSON/CSV reports and local plots; optional MLflow tracking.
- **Automation:** GitHub Actions runs backend tests and builds the frontend.

## Quick start: Windows PowerShell

Requirements: Python 3.11 or newer, Node.js 20 or newer, and npm. Docker is optional for local development.

### 1. Install dependencies and prepare benchmark data

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
python -m pip install -r ml/requirements.txt
python scripts/download_dataset.py --channel P-1 --channel A-1
```

The downloader uses the pinned mirror revision and writes data plus a provenance manifest under the ignored `data/` directory. Downloading all available channels is supported by omitting `--channel`. See [dataset documentation](docs/dataset.md) for file layout, label alignment, and source metadata caveats.

### 2. Start the API with a local SQLite database

In the same activated PowerShell session, set SQLite and the browser origin, apply the migration, then start FastAPI:

```powershell
$env:DATABASE_URL = "sqlite:///./artifacts/orbital.db"
$env:FRONTEND_ORIGIN = "http://localhost:3000"
python -m alembic -c backend/alembic.ini upgrade head
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

API health: <http://localhost:8000/api/v1/health> · readiness: <http://localhost:8000/api/v1/ready> · OpenAPI: <http://localhost:8000/docs>.

### 3. Start the frontend

Open another terminal in the repository:

```powershell
Set-Location frontend
npm ci
$env:NEXT_PUBLIC_API_URL = "http://localhost:8000/api/v1"
npm run dev
```

Open **<http://localhost:3000>**. Use `localhost` to match the API's default CORS origin. The frontend can render without data, but telemetry, checkpoints, and reports require the corresponding local dataset/model/report artifacts.

### Optional: train and evaluate P-1

After downloading P-1, create local checkpoints and a held-out report:

```powershell
python scripts/train_models.py P-1 --epochs 50
python scripts/verify_checkpoints.py P-1
python scripts/evaluate_models.py P-1
```

Training and evaluation output is written under the ignored `artifacts/` directory. See [model methodology](docs/models.md), [evaluation protocol](docs/EVALUATION_PROTOCOL.md), and [experiment results](docs/EXPERIMENT_RESULTS.md).

### Docker Compose

On a machine with Docker Desktop, prepare the dataset on the host first, then run:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Compose starts PostgreSQL 16, applies the API migration, and starts the API and frontend. The example environment targets the Compose database service. Dataset files and model/evaluation artifacts stay in local mounted directories; do not commit `.env`, downloaded data, checkpoints, or generated evaluation output.

## API overview

Base path: `/api/v1`.

| Route | Purpose |
| --- | --- |
| `GET /health`, `GET /ready` | Process health and dependency/data readiness. |
| `GET /datasets`, `GET /channels` | Dataset provenance and per-channel availability. |
| `GET /telemetry/{channel_id}` | Paged train/test values, labels, and optional model scores. |
| `GET /models/{channel_id}` | Supported model families and local checkpoint metadata. |
| `POST /training`, `GET /training/{job_id}` | Queue and inspect a model-comparison training job. |
| `POST /anomalies/scan`, `GET /anomalies` | Generate and list persisted anomaly events. |
| `GET /evaluations/{channel_id}`, `/experiments` | Report-backed evaluation and experiment metadata. |
| `/simulations` and `/simulations/{session_id}/stream` | Historical replay controls and WebSocket sample stream. |

More details are in [backend API and persistence](docs/backend.md).

## Current research result and limits

The checked-in research report covers one held-out P-1 channel (8,505 test samples) from Telemanom mirror revision `2d22e1061be83a88b7b9e48df35163d5147adc9d`. Its point-level F1 values are low: Isolation Forest **0.0052**, LSTM forecaster **0.0278**, LSTM autoencoder **0.0143**, and GRU forecaster **0.0323**. These are pilot results, not fleet-wide or operational performance claims. The benchmark convention treats unlabeled test points as negative, and event matching permits any one-timestep overlap.

Channels are anonymized and do not identify spacecraft components. Historical replay is not a live spacecraft feed. Training jobs currently run as API background tasks and are intended for a single development instance rather than a distributed job queue. See [research methodology](docs/RESEARCH_METHODOLOGY.md) and [experiment results](docs/EXPERIMENT_RESULTS.md) for details.

## Checks

```powershell
python -m pytest -q
python -m compileall -q backend ml scripts tests
Set-Location frontend
npm run typecheck
npm run build
npm run smoke
```

`npm run smoke` checks the server-rendered page after the build. Browser workflows have also been exercised against local API data. The responsive layout is implemented; viewport checks at tablet and mobile widths remain a follow-up. `npm run lint` currently opens Next.js's interactive ESLint setup prompt because the repository does not yet have an ESLint configuration.

## Repository layout

```text
backend/       FastAPI routes, schemas, services, persistence, migrations
ml/            Dataset handling, preprocessing, model architectures, detection, evaluation
frontend/      Next.js mission-control UI and typed API client
scripts/       Dataset, training, checkpoint, and evaluation commands
configs/       Model and runtime configuration
tests/         Backend, data, model, and evaluation tests
docs/          Architecture, methodology, API guides, stage reports, screenshots
```

## Release

The `v0.1.0` release is the first integrated research-preview release. See [CHANGELOG.md](CHANGELOG.md) and [GitHub Releases](https://github.com/DDharm007/Orbital-Sentinel/releases).

## References and dataset terms

- [Telemanom source repository](https://github.com/khundman/telemanom)
- Hundman et al., *Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding*, KDD 2018, [arXiv:1802.04431](https://arxiv.org/abs/1802.04431)
- [Pinned Telemanom dataset mirror](https://huggingface.co/datasets/appleparan/telemanom)

Follow the dataset's original terms and citation requirements when downloading or redistributing its data.
