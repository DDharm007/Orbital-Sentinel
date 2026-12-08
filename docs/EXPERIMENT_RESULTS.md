# Experiment results

## Run scope

This pilot evaluates EXP-001 through EXP-004 checkpoints on the held-out P-1 test array from Telemanom mirror revision `2d22e1061be83a88b7b9e48df35163d5147adc9d`. The split is 2,441 fitting rows, 431 validation rows, and 8,505 held-out test rows. Thresholds were selected at the 0.99 validation-score quantile; test labels were used only for reporting. Metrics treat all unlabeled points as negative and exclude forecast warmup scores.

## Static validation thresholds

| Model | Point precision | Point recall | Point F1 | FPR | ROC-AUC | Average precision | Event F1 | False alarm events |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Isolation Forest | 0.0909 | 0.0027 | 0.0052 | 0.0026 | 0.6335 | 0.1628 | 0.2000 | 15 |
| LSTM forecaster | 0.1071 | 0.0160 | 0.0278 | 0.0130 | 0.4922 | 0.0887 | 0.0526 | 108 |
| LSTM autoencoder | 0.0698 | 0.0080 | 0.0143 | 0.0103 | 0.3798 | 0.0693 | 0.0984 | 55 |
| GRU forecaster | 0.1217 | 0.0186 | 0.0323 | 0.0131 | 0.4700 | 0.0853 | 0.0517 | 110 |

The detectors have low point recall at this operating threshold. The high event recall for recurrent models is driven by the permissive any-overlap event match and should not be read as strong point-level detection. The results do not support a claim of useful operational detection performance.

## Causal dynamic threshold comparison

The trailing-score policy reduced false alarm events for the LSTM forecaster (108 to 90), autoencoder (55 to 47), and GRU (110 to 84), while point recall remained low (0.0133, 0.0080, and 0.0160 respectively). Isolation Forest results were unchanged. This is an unsupervised adaptation comparison, not a test-label-tuned threshold.

Exact confusion counts, score curves, event ranges, runtime, and threshold checks are in the generated `artifacts/evaluation/P-1/report.json`, `comparison.csv`, `grouping-ablation.csv`, `curves.png`, and `confusion-matrices.png`. These generated artifacts are intentionally not versioned; rerun `python scripts/evaluate_models.py P-1` to reproduce them from the local dataset and checkpoints.

## Limitations

Only one channel was evaluated. The dataset's unlabeled samples are assumed negative, which can inflate measured false positives if labels are incomplete. Events are matched if one timestep overlaps, which is permissive. Runtime observations are single-run measurements on this host. These anonymized benchmark channels cannot identify or diagnose actual spacecraft component failures.
