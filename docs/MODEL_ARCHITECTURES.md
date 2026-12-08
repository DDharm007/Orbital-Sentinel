# Model architectures

- **Isolation Forest:** scores causal rolling features consisting of the current value, first difference, and rolling mean and standard deviation over 8 and 32 samples.
- **LSTM forecaster:** predicts the next normalized value from a 32-step LSTM history. Absolute residual is aligned to the predicted timestep; the first 32 points have no score.
- **LSTM autoencoder:** encodes and reconstructs 32-step sequences. Squared reconstruction errors are averaged over overlapping windows per timestep, then square-rooted.
- **GRU detector:** predicts the next normalized value from a 32-step GRU history. Absolute residual is the anomaly score and has the same 32-step warmup.

P-1 training used a single univariate input, hidden size 32, one recurrent layer, batch size 64, Adam learning rate 0.001, seed 42, and up to 15 epochs. The best validation-loss checkpoints were selected for recurrent models. The Isolation Forest used 200 estimators and seed 42. All four checkpoints are locally stored under `artifacts/models/P-1/`; they are not committed.

These are baseline architectures. They do not use multivariate cross-channel attribution, spacecraft operating context, or domain-specific fault labels. Their outputs identify deviations from learned benchmark patterns and do not diagnose component failures.
