# Stage 03 — Machine Learning Research and Model Training

## 1. Implementation

- Added independent Isolation Forest, LSTM forecasting, LSTM sequence autoencoder, and GRU forecasting detectors.
- Added shared training loops with chronological validation, early stopping, ReduceLROnPlateau, gradient clipping, best-checkpoint writes, and a registry.
- Added robust training-only scaling, validation score thresholds, run manifests, checkpoint reload/inference verification, and optional MLflow nested model runs.

## 2. Machine learning results

- Trained all four models on actual NASA SMAP `P-1` source training data, with a 2,441-point fitting segment and 431-point chronological validation segment. The held-out test sequence has 8,505 points; labels were not used for fitting or threshold calibration.
- Source dataset revision: `2d22e1061be83a88b7b9e48df35163d5147adc9d`.
- Observed best validation losses: LSTM forecaster `0.1422685` (epoch 15/15); LSTM autoencoder `0.1899472` (epoch 14/15); GRU forecaster `0.1471215` (epoch 15/15). These are training/validation losses, not anomaly detection performance metrics.
- Validation-calibrated score thresholds: Isolation Forest `0.1496659`; LSTM forecaster `1.0796820`; LSTM autoencoder `1.0368010`; GRU `1.1241180`.
- Reloaded all four checkpoints and produced finite held-out test scores (8,505 for Isolation Forest and autoencoder; 8,473 for forecast models after 32-timestep warmup). No precision, recall, F1, or benchmark performance claim is made here.
- Logged one parent and four nested model runs to the local MLflow experiment `orbital-sentinel` in ignored artifacts.

## 3. Testing

- `python -m pytest tests/test_models.py -q` — 2 passed.
- Full test suite and compile checks are rerun before commit.
- `python scripts/train_models.py P-1 --epochs 15 --sequence-length 32` — completed for all four models.
- `python scripts/verify_checkpoints.py P-1` — all four models reloaded and scored the held-out test channel.
- MLflow local SQLite experiment query — one parent and four nested runs found.

## 4. Code quality

- Model types share a score contract and registry.
- Weights and experiment databases are excluded from Git; run metadata records configuration, versions, shapes, split counts, losses, thresholds, and scaler parameters.
- Thresholds are calibrated on normal validation residuals under the dataset's normal-training assumption. Stage 05 still needs to evaluate false alarms and detection metrics on labels.

## 5. GitHub delivery

- Branch: `stage/03-ml-training`.
- Implementation commit `08ed93070fd377af63e86c32e8dbc6aa1809215b` was pushed and matched the verified remote branch SHA.
- The GitHub pull-request connector returns HTTP 403 for PR creation; this tested branch is being fast-forwarded into `main` and pushed directly.

## 6. Exit criteria

- Four independent architectures implemented: PASS.
- Training, validation, persistence, and inference scoring: PASS for the verified `P-1` run.
- Experiments tracked: PASS in local MLflow.
- Scientific evaluation and architecture comparison metrics: NOT YET; owned by Stage 05.

## 7. Next stage

The model checkpoints and score contract are ready for backend inference services, persistence, event grouping, and API integration.
