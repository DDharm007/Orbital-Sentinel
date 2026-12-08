# Dataset documentation

The evaluation uses the NASA SMAP/MSL telemetry anomaly benchmark distributed with Telemanom. The local cache's provenance file identifies mirror repository `appleparan/telemanom` at revision `2d22e1061be83a88b7b9e48df35163d5147adc9d`. The cache contains official train/test NumPy arrays and `labeled_anomalies.csv`; arrays and reports remain untracked under `data/` and `artifacts/`.

SMAP channel P-1 has a training array of shape `(2872, 25)` and a test array of shape `(8505, 25)`. The current model uses only column 0. Its label row contains three inclusive anomaly intervals, totaling 751 positive test timesteps. The report records the exact intervals and revision. These figures describe the local P-1 cache and do not describe all SMAP/MSL channels.

The loader validates label length, interval boundaries, spacecraft, and feature dimensions. It rejects ambiguous conflicting label rows, including the known conflicting P-2 entries. See [dataset acquisition and source notes](dataset.md) for caching and source caveats.
