# Model and training methodology

Stage 03 provides four separately persisted anomaly detectors:

- Isolation Forest on causal rolling telemetry statistics (value, first difference, and rolling mean/standard deviation).
- LSTM next-step forecaster; absolute prediction residual is the anomaly score.
- LSTM sequence autoencoder; overlapping reconstruction residuals are averaged per timestep.
- GRU next-step forecaster; absolute prediction residual is the anomaly score.

All models currently use the first array column (the target telemetry stream); one-hot command context is preserved by the loader but not yet used by the detectors. The neural models share the same univariate training and scoring interface for reproducible comparisons. This is a baseline research configuration, not a component-failure diagnosis system.

The benchmark's `train` sequence is treated as nominal training data. Orbital Sentinel takes its first 85% as the fitting segment and the final 15% as a chronological validation segment. A robust scaler is fitted only on the fitting segment. Neural forecasters use a configurable lookback; the autoencoder reconstructs equal-length windows. Training uses Adam, gradient clipping, a validation loss scheduler, and patience-based early stopping. Best checkpoints contain model weights and metadata. Training data, model checkpoints, MLflow databases, and outputs remain in the ignored `artifacts/` directory.

For each neural model, the anomaly threshold is the 99th percentile of its validation residuals; Isolation Forest uses the corresponding validation score quantile. This quantile choice is a configurable baseline and must be evaluated on held-out labeled test observations before it is presented as a useful false-alarm operating point. Warmup residuals for forecasting models are NaN because no full lookback exists; evaluation must align labels to finite score indices.

An optional MLflow dependency is pinned separately in `ml/requirements-tracking.txt`. Set `MLFLOW_TRACKING_URI` (for example, `sqlite:///artifacts/mlflow.db`) to log a parent channel run and one nested run per architecture. Without a URI, the deterministic local JSON run manifest is still written.
