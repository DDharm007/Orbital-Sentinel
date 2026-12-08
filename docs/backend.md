# Backend API and persistence

The FastAPI service exposes versioned routes under `/api/v1`. OpenAPI is available at `/docs` when the service is running.

## Research routes

- `GET /health` reports API process health. `GET /ready` also probes the configured database and reports whether the benchmark label index is configured.
- `GET /datasets` and `GET /channels` report dataset and channel availability. Ambiguous source labels are surfaced and rejected for operations that require a unique label mapping.
- `GET /telemetry/{channel_id}` serves paginated historical train or test values, optional labels, and optional checkpoint scores/predictions. It does not connect to spacecraft systems.
- `GET /models/{channel_id}` reports supported model families and whether a usable checkpoint is registered on disk.
- `POST /anomalies/scan` runs one checkpoint over a selected channel split, groups nearby flagged timesteps, computes severity and a descriptive explanation, then persists each event. `GET /anomalies` lists stored events.
- `POST /training` queues a local model-comparison job; `GET /training/{job_id}` reports its lifecycle. Results and model metadata are written to the configured artifacts directory and database.
- `/experiments` and `/evaluations` expose recorded experiment and evaluation metadata.
- `/simulations` creates a historical replay session. Start, pause, resume, stop, and speed routes control it. The `/simulations/{session_id}/stream` WebSocket emits historical benchmark samples, optional labels and model output, and identifies replay messages explicitly.

## Database and migration

SQLAlchemy uses `DATABASE_URL`. Compose supplies PostgreSQL 16 and waits for its health check before running the API. The initial Alembic revision creates tables for experiments, model metadata, training jobs, anomaly events, and replay sessions. Apply it from the repository root with:

```powershell
alembic -c backend/alembic.ini upgrade head
```

SQLite can be used for local development and tests. Database probe failures mark readiness as `not_ready`; the API health route remains available so process health and dependency readiness can be inspected separately.

## Scope and limitations

Training jobs currently execute in the API process through FastAPI background tasks, so they are suitable for a single development instance rather than a multi-worker production queue. Replay control state is also held in process memory while the session record is persisted. A reconnect can recover the session record, but coordinated control across multiple API workers is not implemented. The API reports historical benchmark telemetry only and does not expose live spacecraft feeds.

The backend tests exercise route functions, OpenAPI registration, SQLite persistence, and migration behavior. HTTP transport and PostgreSQL/container integration could not be exercised in the Windows development sandbox because the local async socketpair setup hangs and Docker is unavailable there.
