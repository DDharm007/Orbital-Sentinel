# Stage 05: Scientific evaluation and backend verification

## 1. Implementation

- Added point metrics, event metrics, confusion counts, ROC-AUC, average precision, static validation thresholds, causal dynamic thresholds, report output, runtime/RSS observations, plotting, and event-grouping ablation.
- Added `scripts/evaluate_models.py` to load real checkpoints, score held-out test data, and write JSON, CSV, precision–recall/ROC curves, and confusion plots under ignored `artifacts/evaluation/`.
- Added a dataset → anomaly API → event grouping → SQLite persistence integration test using a temporary labeled Telemanom-format channel.
- Added methodology, architecture, protocol, dataset, and results documents. Test metrics are described as a one-channel P-1 pilot.

## 2. Machine-learning results

All four saved P-1 checkpoints were reloaded and evaluated on the 8,505-row held-out test array. The source revision is `2d22e1061be83a88b7b9e48df35163d5147adc9d`. Split: 2,441 fitting rows, 431 validation rows; three inclusive labeled intervals cover 751 points. Each static threshold exactly matched the recomputed validation 0.99 quantile (absolute difference 0.0 for all four models).

| Model | Point F1 | Recall | ROC-AUC | Event F1 | False alarms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Isolation Forest | 0.0052 | 0.0027 | 0.6335 | 0.2000 | 15 |
| LSTM forecaster | 0.0278 | 0.0160 | 0.4922 | 0.0526 | 108 |
| LSTM autoencoder | 0.0143 | 0.0080 | 0.3798 | 0.0984 | 55 |
| GRU forecaster | 0.0323 | 0.0186 | 0.4700 | 0.0517 | 110 |

The point detection results are weak and do not support an operational performance claim. Event matching allows any one-timestep overlap, which can produce high event recall despite low point recall. Dataset unlabeled points are treated as normal; that benchmark assumption may count undiscovered anomalies as false positives. No conclusion about other channels is implied.

## 3. Testing

- `python -m pytest -q`: 19 passed.
- `python scripts/evaluate_models.py P-1`: passed; generated `report.json`, `comparison.csv`, `grouping-ablation.csv`, `curves.png`, and `confusion-matrices.png` locally.
- `python -m compileall -q ml/evaluation scripts tests`: passed.
- `git diff --check`: passed.
- Threshold recalculation, point warmup exclusion, event matching, causal thresholds, and the dataset/API/database path are tested.

## 4. Code quality

- Python syntax compilation passed. The held-out protocol is chronological, the scaler/model fitting split excludes validation and test, and thresholds are read from saved validation metadata. Test labels are used only for reporting metrics.
- Runtime and RSS are single-run host measurements, not controlled benchmarks. GPU inference, multi-channel aggregation, bootstrap confidence intervals, and HTTP transport tests remain outside this stage run.

## 5. GitHub delivery

- Branch: `stage/05-evaluation`.
- Commit message: `test(research): implement benchmark evaluation and backend verification`.
- Implementation commit SHA: `6703b1869222f2fd152633d56834e64a99c21f47`.
- Stage branch push: verified; `origin/stage/05-evaluation` matched implementation SHA `6703b1869222f2fd152633d56834e64a99c21f47`.
- Fast-forward merge into `main`: completed.
- `main` remote verification after implementation merge: `6703b1869222f2fd152633d56834e64a99c21f47`.
- This completion report is committed separately and will also be pushed to the stage branch and combined into `main`.

## 6. Exit criteria

- Four architectures evaluated on held-out P-1 data: **pass**.
- Held-out point/event metrics computed: **pass**.
- Test-label leakage into threshold tuning: **none detected**; saved validation thresholds were recomputed and matched.
- Comparative tables, curves, confusion matrices, false-alarm counts, runtime, and grouping ablation: **pass**.
- Dataset-to-model-score/event/API/database integration test: **pass**.
- Scientific limitations and methodology documented: **pass**.
- Dataset-wide evaluation: **not completed**; results are explicitly scoped to one channel.

## 7. Next stage

Stage 06 can integrate report-backed API values and historical telemetry into the mission-control interface. Keep the P-1 result scope and low detection metrics visible; do not present them as fleet-wide or operational performance.
