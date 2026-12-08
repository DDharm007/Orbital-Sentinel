# Research methodology

Orbital Sentinel compares four independently trained detectors on anonymized Telemanom telemetry: an Isolation Forest baseline, an LSTM next-step forecaster, an LSTM sequence autoencoder, and a GRU next-step forecaster. The current result set covers SMAP channel P-1 only; it is a pilot comparison, not a dataset-wide benchmark.

Training uses the first 85% of each channel's training sequence for fitting and the remaining 15% for chronological validation. The robust scaler is fit only on the fitting segment. Each saved model threshold is the 99th percentile of validation anomaly scores. Checkpoint metadata persists the selected architecture/configuration, scaler, threshold, training history where applicable, and checkpoint path.

The held-out test array and its published labels are used only after checkpoints and thresholds have been fixed. The benchmark computes point metrics, event metrics, score ranking metrics, and runtime on test data. It performs no test-label threshold search. Each training/test point is the first telemetry feature column, matching the current model pipeline.

Reported metrics use the published inclusive anomaly intervals. For benchmark point metrics, unlabeled points are treated as negative because the dataset supplies interval annotations rather than exhaustive verified nominal labels. This assumption can count an unannotated anomaly as a false positive. Forecast warmup values with non-finite scores are excluded. Event scores are grouped by contiguous detections unless `--max-gap` is supplied; event matching is one-to-one and requires any shared timestep.

The secondary causal dynamic threshold uses the preceding finite validation and test scores to compute a trailing 0.99 quantile, floored at the static validation threshold. It never reads labels and is reported separately from the static result. It is an unsupervised adaptation comparison, not a tuned operating policy.

Re-run with `python scripts/evaluate_models.py P-1`. JSON, CSV tables, precision–recall/ROC curves, and confusion-matrix plots are written under the ignored `artifacts/evaluation/P-1/` directory. The report contains dataset revision, interval labels, threshold recomputation checks, runtime, and process RSS snapshots.
