# Changelog

## [0.1.0] - 2026-12-08

First integrated research-preview release.

### Added

- Pinned NASA SMAP/MSL Telemanom dataset acquisition, provenance, validation, caching, and channel loading.
- Four anomaly detector families: Isolation Forest, LSTM forecaster, LSTM autoencoder, and GRU forecaster.
- FastAPI endpoints for health/readiness, datasets, telemetry, checkpoints, training jobs, anomaly events, experiments, evaluation reports, and historical replay.
- SQLAlchemy/Alembic persistence with SQLite local development and PostgreSQL Compose support.
- Next.js mission-control screens for overview, telemetry, anomalies, models, research, replay, and settings.
- Held-out evaluation reports with point and event metrics, threshold protocol, confusion counts, runtime observations, and plots.
- User-supplied application screenshots under `docs/screenshots/`.

### Validation

- Backend suite: 20 tests passed.
- Frontend TypeScript type check and optimized production build passed.
- Rendered-page smoke check and desktop browser workflows passed.

### Known limits

- Published metrics are a one-channel P-1 pilot with low point recall and do not establish operational detection performance.
- Dataset and model outputs are local artifacts; they are not included in the release.
- Replay uses historical benchmark data. No spacecraft connection is provided.
- Tablet/mobile visual verification and non-interactive ESLint setup remain follow-up work.
