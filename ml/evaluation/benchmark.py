from __future__ import annotations

import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil

from ml.data.dataset_loader import ChannelData
from ml.detection.event_grouping import group_events
from ml.evaluation.event_metrics import event_metrics
from ml.evaluation.point_metrics import point_metrics
from ml.evaluation.ablation import grouping_ablation
from ml.evaluation.thresholds import causal_dynamic_predictions, static_predictions
from ml.inference.model_loader import load_model_bundle
from ml.models.model_registry import model_names


def evaluate_channel(data: ChannelData, model_root: str | Path, *, max_gap: int = 0) -> dict:
    split_at = int(len(data.train) * .85)
    validation_values = data.train[split_at:, 0]
    test_values = data.test[:, 0]
    models = {}
    for name in model_names():
        directory = Path(model_root) / data.channel_id / name
        process = psutil.Process()
        rss_before = process.memory_info().rss
        load_start = time.perf_counter()
        bundle = load_model_bundle(directory)
        load_seconds = time.perf_counter() - load_start
        validation_scores = bundle.score(validation_values)
        inference_start = time.perf_counter()
        test_scores = bundle.score(test_values)
        inference_seconds = time.perf_counter() - inference_start
        rss_after = process.memory_info().rss
        static = static_predictions(test_scores, bundle.threshold)
        dynamic, dynamic_thresholds = causal_dynamic_predictions(
            validation_scores, test_scores, base_threshold=bundle.threshold)
        finite_validation = validation_scores[np.isfinite(validation_scores)]
        validation_q99 = float(np.quantile(finite_validation, .99))
        models[name] = {
            "checkpoint": str(directory),
            "threshold": {"method": "saved validation 0.99 quantile", "value": float(bundle.threshold),
                          "recomputed_validation_q99": validation_q99,
                          "absolute_recompute_difference": abs(validation_q99 - float(bundle.threshold))},
            "runtime": {"checkpoint_load_seconds": load_seconds, "test_inference_seconds": inference_seconds,
                        "test_points_per_second": len(test_values) / inference_seconds if inference_seconds else None,
                        "process_rss_before_load_mib": rss_before / (1024 ** 2),
                        "process_rss_after_inference_mib": rss_after / (1024 ** 2),
                        "process_rss_delta_mib": (rss_after - rss_before) / (1024 ** 2)},
            "test_points": point_metrics(data.labels, test_scores, static),
            "test_events": event_metrics(data.labels, test_scores, static, max_gap=max_gap),
            "grouping_ablation": grouping_ablation(data.labels, test_scores, bundle.threshold),
            "dynamic_threshold": {
                "method": "causal trailing validation/prior-test 0.99 score quantile, floored at static threshold",
                "window": 512,
                "threshold_min": float(np.min(dynamic_thresholds)),
                "threshold_median": float(np.median(dynamic_thresholds)),
                "threshold_max": float(np.max(dynamic_thresholds)),
                "test_points": point_metrics(data.labels, test_scores, dynamic),
                "test_events": event_metrics(data.labels, test_scores, dynamic, max_gap=max_gap),
            },
            "anomaly_ranges": [{"start": event.start, "end": event.end, "peak_score": event.peak_score,
                                "points": event.points} for event in group_events(test_scores, static, max_gap=max_gap)],
        }
    return {
        "report_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "channel_id": data.channel_id,
        "spacecraft": data.spacecraft,
        "dataset": "NASA SMAP/MSL Telemanom benchmark cache",
        "environment": {"python": platform.python_version(), "platform": platform.platform(),
                         "processor": platform.processor() or "unspecified", "inference_device": "cpu"},
        "protocol": {
            "train_values": split_at,
            "validation_values": len(validation_values),
            "test_values": len(test_values),
            "test_label_intervals": [list(interval) for interval in data.anomaly_sequences],
            "label_semantics": "Published inclusive anomaly intervals are positive; all unlabeled test points are treated as negative for benchmark metrics. This is a benchmark convention, not proof that they are nominal.",
            "threshold_selection": "Model-specific thresholds are read from training metadata and were calibrated at the 0.99 validation-score quantile. No test labels are used for threshold selection.",
            "dynamic_threshold_policy": "At each timestep, use the 0.99 quantile of the preceding finite scores (validation scores seed history, then prior test scores) with a floor at the static validation threshold. Labels are never consulted.",
            "event_matching": "One-to-one matching by any shared inclusive timestep; predicted event grouping max_gap is configurable.",
            "max_gap": max_gap,
            "warmup": "Non-finite model scores during forecast warmup are excluded from point metrics and cannot produce events.",
        },
        "models": models,
    }


def comparison_rows(report: dict) -> list[dict]:
    rows = []
    for name, result in report["models"].items():
        for policy, point, event in (("static", result["test_points"], result["test_events"]),
                                     ("causal_dynamic", result["dynamic_threshold"]["test_points"],
                                      result["dynamic_threshold"]["test_events"])):
            rows.append({"channel_id": report["channel_id"], "model": name, "threshold_policy": policy,
                         "point_precision": point["precision"], "point_recall": point["recall"],
                         "point_f1": point["f1"], "false_positive_rate": point["false_positive_rate"],
                         "point_roc_auc": point["roc_auc"], "point_average_precision": point["pr_auc_average_precision"],
                         "event_precision": event["precision"], "event_recall": event["recall"],
                         "event_f1": event["f1"], "false_alarm_events": event["false_alarm_events"],
                         "inference_seconds": report["models"][name]["runtime"]["test_inference_seconds"],
                         "points_per_second": report["models"][name]["runtime"]["test_points_per_second"]})
    return rows
