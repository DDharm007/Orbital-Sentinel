import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.data.cache import cache_root
from ml.data.dataset_loader import TelemanomDataset
from ml.evaluation.benchmark import comparison_rows, evaluate_channel
from ml.evaluation.plots import write_curves
from ml.evaluation.report_generator import write_report
from ml.inference.model_loader import load_model_bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate trained checkpoints on held-out Telemanom test data")
    parser.add_argument("channel")
    parser.add_argument("--root", default=str(cache_root()))
    parser.add_argument("--models", default="artifacts/models")
    parser.add_argument("--output", default="artifacts/evaluation")
    parser.add_argument("--max-gap", type=int, default=0)
    args = parser.parse_args()
    if args.max_gap < 0:
        parser.error("--max-gap must be non-negative")
    data = TelemanomDataset(args.root).load_channel(args.channel)
    report = evaluate_channel(data, args.models, max_gap=args.max_gap)
    provenance_path = Path(args.root) / "provenance.json"
    if provenance_path.is_file():
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        report["dataset_revision"] = provenance.get("revision")
        report["dataset_repository"] = provenance.get("repository")
    output = Path(args.output) / data.channel_id
    report_path = write_report(report, output / "report.json")
    rows = comparison_rows(report)
    with (output / "comparison.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    ablation_rows = []
    for name, result in report["models"].items():
        for item in result["grouping_ablation"]:
            ablation_rows.append({"model": name, "max_gap": item["max_gap"],
                                  "grouped_events": item["grouped_events"],
                                  "event_precision": item["event_metrics"]["precision"],
                                  "event_recall": item["event_metrics"]["recall"],
                                  "event_f1": item["event_metrics"]["f1"],
                                  "false_alarm_events": item["event_metrics"]["false_alarm_events"]})
    with (output / "grouping-ablation.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(ablation_rows[0]))
        writer.writeheader()
        writer.writerows(ablation_rows)
    outputs = {}
    for name in report["models"]:
        bundle = load_model_bundle(Path(args.models) / data.channel_id / name)
        scores = bundle.score(data.test[:, 0])
        from ml.evaluation.thresholds import static_predictions
        outputs[name] = (scores, static_predictions(scores, bundle.threshold))
    write_curves(data.labels, outputs, output)
    print(report_path)
    for row in rows:
        print(f"{row['model']:20} {row['threshold_policy']:14} point F1={row['point_f1']:.4f} "
              f"event F1={row['event_f1']:.4f} false alarms={row['false_alarm_events']}")


if __name__ == "__main__":
    main()
