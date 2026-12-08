# Stage 02 — NASA Dataset and Data Engineering

## 1. Implementation

- Added reproducible Hugging Face acquisition for original `.npy` channels and source anomaly labels, with the resolved dataset commit and file manifest kept in the ignored local cache.
- Added channel indexing, SMAP/MSL selection, input validation, test-label length checks, inclusive label expansion, dataset integrity reports, chronological split helpers, train-fit-only scaling, explicit missing-value fill, and sliding windows.
- Added channel EDA plotting and source/array report scripts. Added dataset provenance and limitations documentation.

## 2. Machine learning results

N/A; no model training or evaluation was run. Real data loaded from revision `2d22e1061be83a88b7b9e48df35163d5147adc9d` for SMAP `A-1` and MSL `M-6`. Observed shapes: SMAP `(2880, 25)` train and `(8640, 25)` test; MSL `(1565, 55)` train and `(2049, 55)` test. Their aligned source intervals label 85 and 181 test timesteps, respectively. No scientific performance metrics are claimed.

The official source label CSV contains conflicting `P-2` intervals. The loader flags this channel as ambiguous and does not assign its labels.

## 3. Testing

- `python -m pytest -q` — 8 passed.
- `python -m compileall -q backend ml tests scripts` — passed.
- Acquired and loaded one actual SMAP and one actual MSL channel, checked array/label alignment and reported source commit.
- Generated `artifacts/dataset-integrity.json` and `artifacts/eda/A-1.png` from acquired data. Artifacts and dataset files are ignored by Git.

## 4. Code quality

- Preprocessing fits scalers only on explicitly supplied training observations.
- The loader rejects mismatched label lengths, non-finite infinities, bad dimensions, and ambiguous duplicate labels.
- ML requirements are pinned. CI now installs them and runs the test suite.

## 5. GitHub delivery

- Branch: `stage/02-data-engineering`.
- Implementation commits `c007f78c532e5abbda081a27def492a5543114c2` and `0306f5f78ce39361b1219fc63090c19a2dca739e` were pushed; the latter matched the verified remote branch SHA.
- Pull-request creation through the connected GitHub integration returned HTTP 403 (`Resource not accessible by integration`). The branch is being merged by a local fast-forward and direct push, as authorized for this stage.

## 6. Exit criteria

- SMAP and MSL load: PASS for verified sample channels.
- Labels align to test sequences: PASS for both downloaded channels.
- Preprocessing and window helpers: PASS (unit tested).
- Dataset integrity/EDA reports: PASS for downloaded channels; other source channels remain unacquired locally.
- Temporal leakage guard: PASS (scaler fit is separated from transform; chronological boundaries tested).

## 7. Next stage

Data acquisition and preprocessing foundations are ready for model architectures and training pipelines. Training and evaluation results remain to be generated.
