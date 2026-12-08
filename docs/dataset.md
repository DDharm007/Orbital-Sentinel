# Dataset provenance and format

The supported source is `appleparan/telemanom`, a Hugging Face mirror of the NASA SMAP/MSL Telemanom benchmark. The mirror publishes original NumPy files under `data/data/{train,test}/{CHANNEL}.npy`, plus `labeled_anomalies.csv`. Each array is time by feature; column 0 is the target telemetry value and remaining columns are command context. The loader preserves all columns. Labels describe inclusive `[start, end]` intervals in the test sequence and are expanded only after the test length matches the metadata.

The downloader resolves the current source ref to a commit SHA and stores that SHA and downloaded paths in ignored `data/provenance.json`. Data and model files are not committed. For repeatable acquisition of a historical version, pass a fixed revision through the downloader configuration before downloading.

## Source references

- [Telemanom source repository](https://github.com/khundman/telemanom)
- [NASA telemetry anomaly paper](https://arxiv.org/abs/1802.04431)
- [Hugging Face dataset mirror and data card](https://huggingface.co/datasets/appleparan/telemanom)
- [Original anomaly label CSV](https://raw.githubusercontent.com/khundman/telemanom/master/labeled_anomalies.csv)

## Integrity notes

The original label CSV contains two different rows for `P-2` with the same advertised test length and conflicting anomaly intervals (`[5350, 6575]` and `[5300, 6420]`). The loader reports that channel as ambiguous and refuses to produce labels for it. Other channels remain accessible. Do not resolve this conflict by silently selecting or combining the intervals; any scientific run that includes `P-2` must explicitly record a source correction.

The dataset's channel identifiers are anonymized. They do not establish the physical meaning of a sensor or justify diagnosis of spacecraft components.

## Local verified sample

Stage 02 acquired and loaded SMAP `A-1` and MSL `M-6` from source revision `2d22e1061be83a88b7b9e48df35163d5147adc9d`. The observed arrays are `(2880, 25)` and `(8640, 25)` for SMAP train/test, and `(1565, 55)` and `(2049, 55)` for MSL train/test. The aligned source labels mark 85 and 181 inclusive test timesteps, respectively. These are counts from the two locally downloaded source channels, not model results or benchmark-wide summary claims. The full dataset has not been downloaded into this workspace.
