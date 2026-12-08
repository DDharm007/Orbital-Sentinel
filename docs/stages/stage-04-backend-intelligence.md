# Stage 04: Backend and anomaly intelligence

## Delivered

- Added calibrated score thresholds, explicit validation-calibrated ensemble scoring, event grouping, severity tiers, and event explanations in `ml/detection/`.
- Added versioned API routes for dataset/channel discovery, paginated historical telemetry, checkpoint availability, anomaly scans and persisted events, training jobs, experiment/evaluation records, and controllable WebSocket replay.
- Added SQLAlchemy records and repositories for experiments, model metadata, jobs, anomaly events, and replay sessions, plus an initial Alembic migration.
- Added PostgreSQL-backed Compose services, health checks, and migration-on-startup for the API container. SQLite remains supported for local development and unit tests.
- Documented endpoint contracts, setup, and process-local limitations in [backend API and persistence](../backend.md).

## Verification

- `python -m pytest -q`: 15 passed.
- `python -m compileall -q backend ml tests`: passed.
- `alembic -c backend/alembic.ini upgrade head` and `current` against a temporary SQLite database: revision `0001_initial` applied and reported as head.
- `git diff --check`: passed before commit.

The route behavior, OpenAPI registrations, SQLite event persistence, and schema migration were checked. HTTP client transport tests could not run in this Windows sandbox because the local asyncio socketpair initialization hangs. Docker and a PostgreSQL service are unavailable here, so the Compose/PostgreSQL path still needs an environment with Docker to exercise.

## Operational boundaries

Training tasks run as in-process FastAPI background tasks and replay control state is held in process memory. These flows are for a single development API instance; distributed job execution and multi-worker replay coordination are not implemented. Replay messages are marked as historical benchmark data and do not represent a live spacecraft feed.
