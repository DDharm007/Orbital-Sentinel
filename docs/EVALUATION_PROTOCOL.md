# Evaluation protocol

## Split and thresholds

For the current P-1 run, the official training array has 2,872 rows and the official test array has 8,505 rows. The first 2,441 training rows fit the scaler and models; the final 431 are validation. Test labels do not enter training or threshold selection. Each checkpoint's saved threshold is its model-specific validation score 0.99 quantile; the evaluator recomputes that quantile and records the difference.

## Point metrics

Scores are compared with binary interval labels at the same timestep. Precision, recall, F1, false-positive rate, confusion counts, ROC-AUC, and average precision are reported. Forecast warmup NaNs are excluded. ROC-AUC is omitted if only one label class remains; average precision is omitted if there are no positive labels.

## Event metrics

Adjacent predicted points form one event; `--max-gap N` joins detections separated by at most N unflagged timesteps. A predicted event matches one ground-truth interval when their inclusive ranges share at least one timestep. Greedy matching sorts by overlap size and matches each predicted and true event at most once. False alarm events per channel equal unmatched predicted events for the single-channel report.

## Threshold comparison and ablation

The static policy uses the saved validation threshold. The separately reported causal dynamic policy recomputes a rolling 0.99 quantile from the preceding 512 finite scores, seeded by validation, and never lowers the threshold below the static value. The grouping ablation compares gap values 0, 1, and 3 while holding scores and the static threshold fixed. These settings are descriptive comparisons; no setting is selected using test labels.

## Interpretation limits

All unlabeled observations are treated as normal for benchmark metrics, although labels may be incomplete. Test metrics therefore depend on that assumption. P-1 is only one channel and its three labeled events do not support broad generalization claims. Runtime and RSS are single-process, single-run observations on the current host, not controlled performance benchmarks. The current implementation reports point and event metrics but does not bootstrap confidence intervals.
