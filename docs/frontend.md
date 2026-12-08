# Mission control frontend

The Next.js client presents one workspace with seven views: Mission overview, Telemetry explorer, Anomaly intelligence, Model laboratory, Research & evaluation, Historical replay, and Settings. The navigation compresses at tablet widths and becomes a horizontally scrollable icon rail on mobile. Keyboard focus remains visible.

## Backend data

The client uses `NEXT_PUBLIC_API_URL` (default `http://localhost:8000/api/v1`) and typed requests for health/readiness, datasets, channels, telemetry, checkpoint availability, anomaly events, evaluation reports, experiments, training jobs, and replay sessions. Errors appear as connection or per-view empty states. Scientific counters and metrics are only shown when the API returns them.

Telemetry plots show the first feature column, published test labels, and optional checkpoint score summary. The API paginates 2,000 points at a time. The model laboratory shows checkpoint availability, thresholds, held-out results, and saved train/validation loss curves when present. Training status follows the job API lifecycle and does not synthesize percentage progress. Research tables use the evaluation API report and show the label assumption. Replay uses the historical WebSocket endpoint and shows only samples received from that stream.

Settings let the user choose a default model and panel density; both are stored in browser local storage. Dataset provenance and API readiness are read-only values returned by the backend.

## Development checks

Run `npm run typecheck`, `npm run build`, then `npm run smoke` from `frontend/`. The smoke check inspects the generated server-rendered page for navigation, the dashboard title, and the historical-data disclaimer. Desktop browser workflows have been exercised against the local API: navigation, checkpoint scoring, anomaly scans, report rendering, replay controls and streaming, training status, and preference persistence. Tablet/mobile viewport review remains outstanding. `npm run lint` currently invokes Next's interactive ESLint setup prompt because the repository has no ESLint configuration or ESLint dependency.

The visual direction was informed by the Unslop skill by Damir Sokolovsky, licensed under CC BY 4.0.
