"""Model evaluation utilities for AgriSense AI crop classification.

Computes accuracy, precision, recall, F1-score, per-class metrics, and the
confusion matrix on the held-out test split, saving structured JSON and CSV
reports under machine_learning/reports/.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
import tensorflow as tf

from machine_learning.crop_dataset import build_tf_dataset, discover_and_split_dataset

ML_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_DIR = ML_DIR.parent / "datasets" / "crop_images"
DEFAULT_MODEL_PATH = ML_DIR / "models" / "crop_classifier.keras"
DEFAULT_LABELS_PATH = ML_DIR / "models" / "crop_labels.json"
DEFAULT_REPORTS_DIR = ML_DIR / "reports"


def evaluate_model(
    model: tf.keras.Model,
    test_dataset: tf.data.Dataset,
    class_names: list[str],
    reports_dir: Path = DEFAULT_REPORTS_DIR,
) -> dict[str, Any]:
    """Evaluate a trained Keras classifier on a test dataset and write reports."""
    y_true_batches: list[np.ndarray] = []
    y_prob_batches: list[np.ndarray] = []

    for batch_images, batch_labels in test_dataset:
        probs = model.predict(batch_images, verbose=0)
        y_prob_batches.append(probs)
        y_true_batches.append(batch_labels.numpy())

    y_true = np.concatenate(y_true_batches, axis=0)
    y_probs = np.concatenate(y_prob_batches, axis=0)
    y_pred = np.argmax(y_probs, axis=1)

    accuracy = float(accuracy_score(y_true, y_pred))
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )
    per_class = classification_report(
        y_true,
        y_pred,
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(y_true, y_pred, labels=list(range(len(class_names))))

    report = {
        "test_samples": int(len(y_true)),
        "class_names": class_names,
        "accuracy": round(accuracy, 4),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "macro_f1": round(float(macro_f1), 4),
        "weighted_precision": round(float(weighted_p), 4),
        "weighted_recall": round(float(weighted_r), 4),
        "weighted_f1": round(float(weighted_f1), 4),
        "per_class_metrics": per_class,
        "confusion_matrix": matrix.tolist(),
    }

    reports_dir.mkdir(parents=True, exist_ok=True)
    report_json_path = reports_dir / "crop_evaluation_report.json"
    report_json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    matrix_csv_path = reports_dir / "confusion_matrix.csv"
    with matrix_csv_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["actual \\ predicted", *class_names])
        for row_idx, class_name in enumerate(class_names):
            writer.writerow([class_name, *matrix[row_idx].tolist()])

    return report


def print_evaluation_summary(report: dict[str, Any]) -> None:
    """Display human-readable evaluation metrics and confusion matrix."""
    print("\n=== Test Set Evaluation Summary ===")
    print(f"Samples tested     : {report['test_samples']}")
    print(f"Accuracy           : {report['accuracy'] * 100:.2f}%")
    print(f"Macro Precision    : {report['macro_precision'] * 100:.2f}%")
    print(f"Macro Recall       : {report['macro_recall'] * 100:.2f}%")
    print(f"Macro F1-Score     : {report['macro_f1'] * 100:.2f}%")
    print(f"Weighted Precision : {report['weighted_precision'] * 100:.2f}%")
    print(f"Weighted Recall    : {report['weighted_recall'] * 100:.2f}%")

    print("\nConfusion Matrix (rows = actual, columns = predicted):")
    classes = report["class_names"]
    print("Actual \\ Pred | " + " | ".join(classes))
    for class_name, row in zip(classes, report["confusion_matrix"]):
        print(f"{class_name:<13} | " + " | ".join(str(val) for val in row))


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the trained AgriSense AI crop classifier.")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--model-path", type=Path, default=DEFAULT_MODEL_PATH)
    parser.add_argument("--labels-path", type=Path, default=DEFAULT_LABELS_PATH)
    parser.add_argument("--reports-dir", type=Path, default=DEFAULT_REPORTS_DIR)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if not args.model_path.is_file() or not args.labels_path.is_file():
        raise FileNotFoundError(
            f"Missing trained model or labels file ({args.model_path}, {args.labels_path})."
        )

    class_names = json.loads(args.labels_path.read_text(encoding="utf-8"))
    splits = discover_and_split_dataset(args.dataset_dir, random_seed=args.seed)
    if splits.class_names != class_names:
        raise ValueError(
            f"Dataset classes {splits.class_names} do not match saved labels {class_names}."
        )

    test_ds = build_tf_dataset(
        splits.test_paths,
        splits.test_labels,
        batch_size=args.batch_size,
        shuffle=False,
    )
    model = tf.keras.models.load_model(args.model_path)
    report = evaluate_model(model, test_ds, class_names, reports_dir=args.reports_dir)
    print_evaluation_summary(report)


if __name__ == "__main__":
    main()
