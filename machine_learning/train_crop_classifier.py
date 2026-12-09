"""Modular MobileNetV2 transfer-learning training pipeline for Crop Identification.

Run from the AgriSense_AI project root after placing real labeled crop images in:
    datasets/crop_images/<crop_class>/*.jpg

Example:
    python -m machine_learning.train_crop_classifier
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import tensorflow as tf

from machine_learning.crop_dataset import build_tf_dataset, discover_and_split_dataset
from machine_learning.evaluate_crop_classifier import evaluate_model, print_evaluation_summary

ML_DIR = Path(__file__).resolve().parent
DEFAULT_DATASET_DIR = ML_DIR.parent / "datasets" / "crop_images"
MODELS_DIR = ML_DIR / "models"
REPORTS_DIR = ML_DIR / "reports"
INPUT_SIZE = (224, 224)


def build_mobilenetv2_model(num_classes: int) -> tuple[tf.keras.Model, tf.keras.Model]:
    """Build a MobileNetV2 transfer-learning classifier with embedded preprocessing."""
    data_augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical"),
            tf.keras.layers.RandomRotation(0.18),
            tf.keras.layers.RandomZoom(height_factor=(-0.30, 0.10), width_factor=(-0.30, 0.10)),
            tf.keras.layers.RandomContrast(0.15),
            tf.keras.layers.RandomBrightness(0.12, value_range=(0, 255)),
        ],
        name="training_augmentation",
    )

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(*INPUT_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=(*INPUT_SIZE, 3), name="crop_rgb_image")
    x = data_augmentation(inputs)
    # MobileNetV2 expects [-1, 1] scaled inputs; Rescaling serializes natively in .keras.
    x = tf.keras.layers.Rescaling(scale=1.0 / 127.5, offset=-1.0, name="mobilenet_rescale")(x)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_avg_pool")(x)
    x = tf.keras.layers.Dropout(0.3, name="head_dropout")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="crop_predictions")(x)

    model = tf.keras.Model(inputs=inputs, outputs=outputs, name="agrisense_mobilenetv2_crop_id")
    return model, base_model


def train(
    dataset_dir: Path,
    epochs_head: int = 15,
    epochs_finetune: int = 10,
    batch_size: int = 32,
    seed: int = 42,
    skip_finetune: bool = False,
    confidence_threshold: float = 0.45,
) -> None:
    """Validate dataset, train MobileNetV2 in two stages, evaluate, and save artifacts."""
    tf.keras.utils.set_random_seed(seed)

    splits = discover_and_split_dataset(
        dataset_dir,
        val_ratio=0.15,
        test_ratio=0.15,
        random_seed=seed,
        min_images_per_class=100,
    )
    print(f"Classes found ({len(splits.class_names)}): {splits.class_names}")
    print(
        f"Split sizes -> Train: {len(splits.train_paths)}, "
        f"Validation: {len(splits.val_paths)}, Test: {len(splits.test_paths)}"
    )
    if splits.skipped_files:
        print(f"Skipped {len(splits.skipped_files)} unreadable or corrupt image files.")

    train_ds = build_tf_dataset(
        splits.train_paths, splits.train_labels, image_size=INPUT_SIZE, batch_size=batch_size, shuffle=True, seed=seed
    )
    val_ds = (
        build_tf_dataset(
            splits.val_paths, splits.val_labels, image_size=INPUT_SIZE, batch_size=batch_size, shuffle=False
        )
        if splits.val_paths
        else None
    )
    test_ds = build_tf_dataset(
        splits.test_paths, splits.test_labels, image_size=INPUT_SIZE, batch_size=batch_size, shuffle=False
    )

    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODELS_DIR / "crop_classifier.keras"
    labels_path = MODELS_DIR / "crop_labels.json"
    metadata_path = MODELS_DIR / "model_metadata.json"

    model, base_model = build_mobilenetv2_model(num_classes=len(splits.class_names))
    ckpt_monitor = "val_accuracy" if val_ds is not None else "loss"
    ckpt_mode = "max" if val_ds is not None else "min"
    es_monitor = "val_loss" if val_ds is not None else "loss"

    # Stage 1: Train only the classification head while keeping ImageNet backbone frozen.
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    head_callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(model_path),
            monitor=ckpt_monitor,
            mode=ckpt_mode,
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor=es_monitor,
            patience=4,
            restore_best_weights=True,
        ),
    ]

    print("\n--- Stage 1: Training classification head ---")
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=epochs_head,
        callbacks=head_callbacks,
    )

    # Stage 2: Optionally unfreeze top backbone layers for fine-tuning at a low learning rate.
    if not skip_finetune and epochs_finetune > 0:
        base_model.trainable = True
        fine_tune_from = max(0, len(base_model.layers) - 30)
        for layer in base_model.layers[:fine_tune_from]:
            layer.trainable = False
        # Keep BatchNormalization layers frozen during small-dataset fine-tuning.
        for layer in base_model.layers[fine_tune_from:]:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )

        finetune_callbacks = [
            tf.keras.callbacks.ModelCheckpoint(
                filepath=str(model_path),
                monitor=ckpt_monitor,
                mode=ckpt_mode,
                save_best_only=True,
                verbose=1,
            ),
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor=es_monitor,
                factor=0.5,
                patience=2,
                min_lr=1e-7,
            ),
            tf.keras.callbacks.EarlyStopping(
                monitor=es_monitor,
                patience=4,
                restore_best_weights=True,
            ),
        ]

        print("\n--- Stage 2: Fine-tuning top MobileNetV2 layers ---")
        model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=epochs_finetune,
            callbacks=finetune_callbacks,
        )

    best_model = tf.keras.models.load_model(model_path)
    labels_path.write_text(json.dumps(splits.class_names, indent=2), encoding="utf-8")

    report = evaluate_model(best_model, test_ds, splits.class_names, reports_dir=REPORTS_DIR)
    print_evaluation_summary(report)

    metadata = {
        "architecture": "MobileNetV2",
        "input_size": list(INPUT_SIZE),
        "pixel_range": "0_255",
        "classes": splits.class_names,
        "class_indices": {cls_name: idx for idx, cls_name in enumerate(splits.class_names)},
        "confidence_threshold": round(float(confidence_threshold), 4),
        "dataset_splits": {
            "train": len(splits.train_paths),
            "validation": len(splits.val_paths),
            "test": len(splits.test_paths),
        },
        "test_accuracy": report["accuracy"],
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"\nSaved trained model to: {model_path}")
    print(f"Saved class labels to : {labels_path}")
    print(f"Saved metadata to     : {metadata_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Train AgriSense AI Crop Identification CNN.")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_DATASET_DIR)
    parser.add_argument("--epochs-head", type=int, default=15)
    parser.add_argument("--epochs-finetune", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--confidence-threshold", type=float, default=0.45)
    parser.add_argument("--skip-finetune", action="store_true")
    args = parser.parse_args()

    train(
        dataset_dir=args.dataset_dir,
        epochs_head=args.epochs_head,
        epochs_finetune=args.epochs_finetune,
        batch_size=args.batch_size,
        seed=args.seed,
        skip_finetune=args.skip_finetune,
        confidence_threshold=args.confidence_threshold,
    )


if __name__ == "__main__":
    main()
