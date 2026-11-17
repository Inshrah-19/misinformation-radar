"""Shared evaluation helpers (same metrics for every model and every dataset).
Convention: label 1 = Fake is the positive class."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, ConfusionMatrixDisplay)
from src.config import ROOT, LABEL_NAMES

RESULTS_FILE = ROOT / "reports" / "results.csv"


def evaluate(y_true, y_pred, y_score=None, name="model", dataset="isot", split="test"):
    """Return a dict of metrics (Fake = positive class)."""
    row = {
        "model": name, "dataset": dataset, "split": split,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "f1_weighted": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "roc_auc": roc_auc_score(y_true, y_score) if y_score is not None else float("nan"),
        "n": len(y_true),
    }
    return row


def plot_confusion(y_true, y_pred, title="Confusion matrix", save_path=None):
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    disp = ConfusionMatrixDisplay(cm, display_labels=[LABEL_NAMES[0], LABEL_NAMES[1]])
    fig, ax = plt.subplots(figsize=(4.5, 4))
    disp.plot(ax=ax, cmap="Blues", colorbar=False, values_format="d")
    ax.set_title(title)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150)
    plt.show()
    return cm


def log_result(row, path=RESULTS_FILE):
    """Append one result row to reports/results.csv (replaces an older row with the same model/dataset/split)."""
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    new = pd.DataFrame([row])
    if path.exists():
        old = pd.read_csv(path)
        keep = ~((old["model"] == row["model"]) & (old["dataset"] == row["dataset"]) & (old["split"] == row["split"]))
        new = pd.concat([old[keep], new], ignore_index=True)
    new.to_csv(path, index=False)
    return new
