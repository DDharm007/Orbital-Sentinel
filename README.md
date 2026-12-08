# Orbital Sentinel

Research application for exploring NASA SMAP and MSL spacecraft telemetry anomaly detection benchmark data. The application is designed to make provenance, chronological evaluation, and the distinction between historical replay and live spacecraft telemetry explicit.

## Project status

Development proceeds in seven stages. This initial foundation provides the API and UI scaffolding. No benchmark results, trained models, or telemetry are bundled or claimed yet.

## Development

Requirements: Python 3.11+, Node.js 20+, npm. Docker is optional for local development.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload
```

The API health endpoint is `http://localhost:8000/api/v1/health`; interactive API documentation is at `/docs`. The Next.js frontend lives in `frontend/` and can be started with `npm install` followed by `npm run dev`.

Copy `.env.example` to `.env` and adjust connection settings for your environment. Do not commit secrets, datasets, model checkpoints, or evaluation outputs.

## Scientific scope

Orbital Sentinel uses the anonymized NASA SMAP and MSL benchmark distributed with Telemanom. Channel identifiers do not expose enough information to diagnose real spacecraft component failures. Numerical metrics will only be shown when produced by a recorded evaluation run on identified data and model versions. Historical replay is not a connection to an operational spacecraft.

## Architecture

- `backend/`: FastAPI service and versioned API.
- `ml/`: data, preprocessing, models, detection, and evaluation.
- `frontend/`: Next.js mission-control interface.
- `configs/`: explicit runtime and experiment configuration.
- `tests/`: backend and ML tests.
- `docs/`: design and stage completion records.

## License and references

Dataset source: [Telemanom](https://github.com/khundman/telemanom), associated with Hundman et al., *Detecting Spacecraft Anomalies Using LSTMs and Nonparametric Dynamic Thresholding*, KDD 2018, [arXiv:1802.04431](https://arxiv.org/abs/1802.04431). Follow the dataset's original terms and citation requirements when acquiring it.
