from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import precision_recall_curve, roc_curve


def write_curves(labels: np.ndarray, model_outputs: dict[str, tuple[np.ndarray, np.ndarray]], output_dir: str | Path) -> list[Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    valid = {name: (np.asarray(scores, dtype=float), np.asarray(predicted, dtype=np.uint8))
             for name, (scores, predicted) in model_outputs.items()}
    paths = []
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    for name, (scores, _) in valid.items():
        finite = np.isfinite(scores)
        y = np.asarray(labels, dtype=np.uint8)[finite]
        values = scores[finite]
        precision, recall, _ = precision_recall_curve(y, values)
        axes[0].plot(recall, precision, label=name)
        if len(np.unique(y)) == 2:
            fpr, tpr, _ = roc_curve(y, values)
            axes[1].plot(fpr, tpr, label=name)
    axes[0].set(title="Precision–recall", xlabel="Recall", ylabel="Precision", xlim=(0, 1), ylim=(0, 1))
    axes[1].plot([0, 1], [0, 1], color="#777777", linewidth=1, linestyle="--")
    axes[1].set(title="ROC", xlabel="False positive rate", ylabel="True positive rate", xlim=(0, 1), ylim=(0, 1))
    for axis in axes:
        axis.grid(alpha=.2)
        axis.legend(fontsize=8)
    figure.tight_layout()
    curve_path = output / "curves.png"
    figure.savefig(curve_path, dpi=160)
    plt.close(figure)
    paths.append(curve_path)

    names = list(valid)
    matrix = np.zeros((len(names), 4), dtype=int)
    for row, name in enumerate(names):
        scores, predicted = valid[name]
        y = np.asarray(labels, dtype=np.uint8)
        finite = np.isfinite(scores)
        y, predicted = y[finite], predicted[finite]
        matrix[row] = [np.sum((y == 0) & (predicted == 0)), np.sum((y == 0) & (predicted == 1)),
                       np.sum((y == 1) & (predicted == 0)), np.sum((y == 1) & (predicted == 1))]
    figure, axis = plt.subplots(figsize=(7.5, 4.5))
    axis.imshow(matrix, cmap="Blues")
    axis.set(xticks=range(4), xticklabels=["TN", "FP", "FN", "TP"], yticks=range(len(names)), yticklabels=names,
             title="Point confusion counts (static validation thresholds)")
    for row in range(len(names)):
        for column in range(4):
            axis.text(column, row, str(matrix[row, column]), ha="center", va="center", color="black")
    figure.tight_layout()
    matrix_path = output / "confusion-matrices.png"
    figure.savefig(matrix_path, dpi=160)
    plt.close(figure)
    paths.append(matrix_path)
    return paths
