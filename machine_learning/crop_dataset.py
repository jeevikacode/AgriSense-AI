"""Dataset loading, image verification, and stratified train/val/test splitting.

Expects an image folder layout where each crop class has its own subfolder:
    datasets/crop_images/
        jute/
        maize/
        rice/
        sugarcane/
        wheat/
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, UnidentifiedImageError
from sklearn.model_selection import train_test_split
import tensorflow as tf

SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


@dataclass(frozen=True)
class DatasetSplits:
    """Container for stratified file paths and integer class labels."""

    class_names: list[str]
    train_paths: list[str]
    train_labels: list[int]
    val_paths: list[str]
    val_labels: list[int]
    test_paths: list[str]
    test_labels: list[int]
    skipped_files: list[str]


def _is_valid_image(file_path: Path) -> bool:
    """Return True only if the file is a readable non-corrupt image."""
    try:
        with Image.open(file_path) as img:
            img.verify()
        return True
    except (OSError, UnidentifiedImageError, ValueError):
        return False


def _collect_presplit_dir(split_dir: Path, class_names: list[str], min_images: int) -> tuple[list[str], list[int], list[str]]:
    paths: list[str] = []
    labels: list[int] = []
    skipped: list[str] = []
    for label_idx, cls_name in enumerate(class_names):
        folder = split_dir / cls_name
        if not folder.is_dir():
            raise FileNotFoundError(f"Missing class folder '{cls_name}' in split '{split_dir}'.")
        valid_count = 0
        for item in sorted(folder.iterdir()):
            if item.is_file() and item.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
                if _is_valid_image(item):
                    paths.append(str(item))
                    labels.append(label_idx)
                    valid_count += 1
                else:
                    skipped.append(str(item))
        if valid_count < min_images:
            raise ValueError(f"Split '{split_dir.name}/{cls_name}' has only {valid_count} valid images (min {min_images}).")
    return paths, labels, skipped


def discover_and_split_dataset(
    dataset_dir: Path,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    random_seed: int = 42,
    min_images_per_class: int = 100,
) -> DatasetSplits:
    """Scan class folders (or pre-split train/validation/test folders), verify images, and split."""
    if not dataset_dir.is_dir():
        raise FileNotFoundError(
            f"Dataset folder not found: '{dataset_dir}'. "
            "Place class subfolders (or train/validation/test subfolders) inside this directory."
        )

    presplit_train = dataset_dir / "train"
    presplit_val = dataset_dir / "validation"
    presplit_test = dataset_dir / "test"
    if presplit_train.is_dir() and presplit_val.is_dir() and presplit_test.is_dir():
        class_dirs = sorted(
            path for path in presplit_train.iterdir()
            if path.is_dir() and not path.name.startswith(".")
        )
        if len(class_dirs) < 2:
            raise ValueError(f"Expected at least 2 class folders in '{presplit_train}', found {len(class_dirs)}.")
        class_names = [folder.name.strip().lower() for folder in class_dirs]
        folder_names = [folder.name for folder in class_dirs]
        train_paths, train_labels, sk_tr = _collect_presplit_dir(presplit_train, folder_names, max(1, int(min_images_per_class * 0.5)))
        val_paths, val_labels, sk_va = _collect_presplit_dir(presplit_val, folder_names, max(1, int(min_images_per_class * 0.1)))
        test_paths, test_labels, sk_te = _collect_presplit_dir(presplit_test, folder_names, max(1, int(min_images_per_class * 0.1)))
        return DatasetSplits(
            class_names=class_names,
            train_paths=train_paths,
            train_labels=train_labels,
            val_paths=val_paths,
            val_labels=val_labels,
            test_paths=test_paths,
            test_labels=test_labels,
            skipped_files=sk_tr + sk_va + sk_te,
        )

    if val_ratio < 0 or test_ratio <= 0 or (val_ratio + test_ratio) >= 1.0:
        raise ValueError("val_ratio must be >= 0, test_ratio > 0, and their sum < 1.0.")

    class_dirs = sorted(
        path for path in dataset_dir.iterdir()
        if path.is_dir() and not path.name.startswith(".")
    )
    if len(class_dirs) < 2:
        raise ValueError(
            f"Expected at least 2 crop class folders in '{dataset_dir}', found {len(class_dirs)}."
        )

    class_names = [folder.name.strip().lower() for folder in class_dirs]
    all_paths: list[str] = []
    all_labels: list[int] = []
    skipped_files: list[str] = []

    for label_idx, folder in enumerate(class_dirs):
        class_images = [
            item for item in sorted(folder.iterdir())
            if item.is_file() and item.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
        ]
        valid_count = 0
        for image_path in class_images:
            if _is_valid_image(image_path):
                all_paths.append(str(image_path))
                all_labels.append(label_idx)
                valid_count += 1
            else:
                skipped_files.append(str(image_path))

        if valid_count < min_images_per_class:
            raise ValueError(
                f"Class '{folder.name}' has only {valid_count} valid images "
                f"(minimum required: {min_images_per_class})."
            )

    if val_ratio == 0:
        train_paths, test_paths, train_labels, test_labels = train_test_split(
            all_paths,
            all_labels,
            test_size=test_ratio,
            stratify=all_labels,
            random_state=random_seed,
        )
        val_paths: list[str] = []
        val_labels: list[int] = []
    else:
        holdout_ratio = val_ratio + test_ratio
        train_paths, temp_paths, train_labels, temp_labels = train_test_split(
            all_paths,
            all_labels,
            test_size=holdout_ratio,
            stratify=all_labels,
            random_state=random_seed,
        )

        relative_test_ratio = test_ratio / holdout_ratio
        val_paths, test_paths, val_labels, test_labels = train_test_split(
            temp_paths,
            temp_labels,
            test_size=relative_test_ratio,
            stratify=temp_labels,
            random_state=random_seed,
        )

    return DatasetSplits(
        class_names=class_names,
        train_paths=train_paths,
        train_labels=train_labels,
        val_paths=val_paths,
        val_labels=val_labels,
        test_paths=test_paths,
        test_labels=test_labels,
        skipped_files=skipped_files,
    )


def _decode_and_resize(
    file_path: tf.Tensor,
    label: tf.Tensor,
    image_size: tuple[int, int],
) -> tuple[tf.Tensor, tf.Tensor]:
    """Read an image file, decode to RGB, and resize to target dimensions (0-255 float32)."""
    raw_bytes = tf.io.read_file(file_path)
    # decode_image handles JPEG and PNG uniformly; channels=3 guarantees RGB.
    image = tf.io.decode_image(raw_bytes, channels=3, expand_animations=False)
    image.set_shape([None, None, 3])
    resized = tf.image.resize(image, image_size, method=tf.image.ResizeMethod.BILINEAR)
    return tf.cast(resized, tf.float32), label


def build_tf_dataset(
    file_paths: Sequence[str],
    labels: Sequence[int],
    image_size: tuple[int, int] = (224, 224),
    batch_size: int = 32,
    shuffle: bool = False,
    seed: int = 42,
) -> tf.data.Dataset:
    """Create a batched, prefetched tf.data.Dataset for training or evaluation."""
    dataset = tf.data.Dataset.from_tensor_slices((list(file_paths), np.array(labels, dtype=np.int32)))

    if shuffle:
        dataset = dataset.shuffle(buffer_size=len(file_paths), seed=seed, reshuffle_each_iteration=True)

    dataset = dataset.map(
        lambda path, y: _decode_and_resize(path, y, image_size),
        num_parallel_calls=tf.data.AUTOTUNE,
    )
    return dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
