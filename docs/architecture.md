# Architecture

Orbital Sentinel is a local-first research application with four layers:

1. **Data:** `ml/data/` downloads a pinned Telemanom mirror revision, caches channel arrays and labels, validates integrity, and records provenance under `data/`.
2. **Model and evaluation:** `ml/` provides chronological preprocessing, four anomaly detector families, inference scoring, event grouping, and held-out evaluation. Checkpoints and reports are stored locally under `artifacts/`.
3. **API and persistence:** `backend/` exposes versioned FastAPI routes under `/api/v1`. SQLAlchemy and Alembic support SQLite for local use and PostgreSQL through Compose. Anomaly events, training jobs, experiments, and replay sessions are persisted.
4. **Frontend:** `frontend/` is a typed Next.js client that reads API responses and presents telemetry, model, anomaly, research, replay, and system settings views.

The health route reports API process state. The readiness route separately checks database connectivity and whether the local dataset label index is configured. See [backend details](backend.md), [frontend integration](frontend.md), and the root [README](../README.md) for setup and workflows.

Training jobs currently run in API background tasks, and replay control state is process-local. The system is intended for local research and single-instance development, not multi-worker production orchestration.
