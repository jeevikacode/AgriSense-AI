"""Crop identification inference interface for AgriSense AI.

Integrates with a genuine trained TensorFlow / Keras CNN (MobileNetV2) when
valid model artifacts exist under machine_learning/models/. When no trained
model artifact is present, this service reports unavailability honestly without
generating dummy predictions or fabricated confidence scores.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

ML_DIR = Path(__file__).resolve().parent
MODELS_DIR = ML_DIR / "models"
DEFAULT_KERAS_MODEL_PATH = MODELS_DIR / "crop_classifier.keras"
LEGACY_H5_MODEL_PATH = MODELS_DIR / "crop_classifier.h5"
LABELS_PATH = MODELS_DIR / "crop_labels.json"
METADATA_PATH = MODELS_DIR / "model_metadata.json"
KNOWLEDGE_PATH = ML_DIR / "crop_knowledge.json"
DEFAULT_INPUT_SIZE = (224, 224)


@dataclass(frozen=True)
class ModelArtifacts:
    """Resolved file paths for trained crop classification artifacts."""

    model_path: Path | None
    labels_path: Path | None
    metadata_path: Path | None


def _resolve_artifacts() -> ModelArtifacts:
    model_path: Path | None = None
    for candidate in (DEFAULT_KERAS_MODEL_PATH, LEGACY_H5_MODEL_PATH):
        if candidate.is_file() and candidate.stat().st_size > 0:
            model_path = candidate
            break

    labels_path = LABELS_PATH if LABELS_PATH.is_file() else None
    metadata_path = METADATA_PATH if METADATA_PATH.is_file() else None
    return ModelArtifacts(model_path=model_path, labels_path=labels_path, metadata_path=metadata_path)


def _load_crop_knowledge() -> dict[str, dict[str, str]]:
    if not KNOWLEDGE_PATH.is_file():
        return {}
    try:
        data = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _load_metadata(metadata_path: Path | None) -> dict[str, Any]:
    if metadata_path is None or not metadata_path.is_file():
        return {}
    try:
        data = json.loads(metadata_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _load_labels(labels_path: Path) -> list[str]:
    raw = json.loads(labels_path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        labels = [str(item).strip() for item in raw if str(item).strip()]
    elif isinstance(raw, dict):
        ordered = sorted(raw.items(), key=lambda pair: int(pair[0]))
        labels = [str(value).strip() for _, value in ordered if str(value).strip()]
    else:
        raise ValueError("Unsupported crop_labels.json format.")

    if len(labels) < 2:
        raise ValueError("crop_labels.json must contain at least 2 crop classes.")
    return labels


def _check_tensorflow_runtime() -> tuple[bool, str | None]:
    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
        import tensorflow  # noqa: F401
        return True, None
    except ImportError as exc:
        return False, f"Required ML runtime package not installed ({exc.name})."


class CropClassifierService:
    """Lazy-loading wrapper around a trained TensorFlow/Keras crop image classifier."""

    def __init__(self) -> None:
        self._model: Any = None
        self._labels: list[str] | None = None
        self._metadata: dict[str, Any] = {}
        self._loaded_model_path: Path | None = None

    def get_status(self) -> dict[str, Any]:
        """Return honest readiness status for the crop classification model."""
        artifacts = _resolve_artifacts()
        runtime_ok, runtime_error = _check_tensorflow_runtime()

        if artifacts.model_path is None:
            return {
                "model_available": False,
                "status": "model_unavailable",
                "framework": "TensorFlow / Keras MobileNetV2 (transfer learning ready)",
                "reason": "No trained crop classification model file was found.",
                "expected_model_paths": [
                    str(DEFAULT_KERAS_MODEL_PATH.relative_to(ML_DIR.parent)),
                    str(LEGACY_H5_MODEL_PATH.relative_to(ML_DIR.parent)),
                ],
                "expected_labels_path": str(LABELS_PATH.relative_to(ML_DIR.parent)),
                "runtime_installed": runtime_ok,
            }

        if artifacts.labels_path is None:
            return {
                "model_available": False,
                "status": "labels_missing",
                "framework": "TensorFlow / Keras MobileNetV2 (transfer learning ready)",
                "reason": "Trained model file exists, but crop_labels.json is missing.",
                "expected_labels_path": str(LABELS_PATH.relative_to(ML_DIR.parent)),
                "runtime_installed": runtime_ok,
            }

        try:
            labels = _load_labels(artifacts.labels_path)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            return {
                "model_available": False,
                "status": "invalid_labels",
                "framework": "TensorFlow / Keras MobileNetV2",
                "reason": f"Invalid crop_labels.json: {exc}",
                "runtime_installed": runtime_ok,
            }

        if not runtime_ok:
            return {
                "model_available": False,
                "status": "runtime_unavailable",
                "framework": "TensorFlow / Keras MobileNetV2",
                "reason": runtime_error or "ML runtime packages are not installed.",
                "runtime_installed": False,
            }

        metadata = _load_metadata(artifacts.metadata_path)
        input_size = metadata.get("input_size", list(DEFAULT_INPUT_SIZE))

        return {
            "model_available": True,
            "status": "ready",
            "framework": f"TensorFlow / Keras {metadata.get('architecture', 'CNN')}",
            "model_file": artifacts.model_path.name,
            "input_size": input_size,
            "classes_count": len(labels),
            "runtime_installed": True,
        }

    def _ensure_loaded(self) -> tuple[Any, list[str], dict[str, Any]]:
        artifacts = _resolve_artifacts()
        if artifacts.model_path is None or artifacts.labels_path is None:
            raise RuntimeError("Trained crop model artifacts are not available.")

        if (
            self._model is not None
            and self._loaded_model_path == artifacts.model_path
            and self._labels is not None
        ):
            return self._model, self._labels, self._metadata

        import tensorflow as tf  # type: ignore[import-not-found]

        loaded_model = tf.keras.models.load_model(artifacts.model_path)
        loaded_labels = _load_labels(artifacts.labels_path)
        loaded_metadata = _load_metadata(artifacts.metadata_path)

        output_shape = getattr(loaded_model, "output_shape", None)
        if output_shape and len(output_shape) >= 2 and output_shape[-1] != len(loaded_labels):
            raise ValueError(
                f"Model output classes ({output_shape[-1]}) do not match label count ({len(loaded_labels)})."
            )

        self._model = loaded_model
        self._labels = loaded_labels
        self._metadata = loaded_metadata
        self._loaded_model_path = artifacts.model_path
        return self._model, self._labels, self._metadata

    def predict(self, image_bytes: bytes) -> dict[str, Any]:
        """Run genuine model inference when available, or return unavailable status."""
        status = self.get_status()
        if not status["model_available"]:
            return {
                "model_available": False,
                "status": status["status"],
                "message": (
                    "AI crop identification is not yet available because no trained "
                    "model is currently loaded."
                ),
                "reason": status["reason"],
                "predicted_crop": None,
                "confidence": None,
                "crop_info": None,
            }

        import numpy as np  # type: ignore[import-not-found]
        from PIL import Image, ImageOps  # type: ignore[import-not-found]

        model, labels, metadata = self._ensure_loaded()
        raw_size = metadata.get("input_size", list(DEFAULT_INPUT_SIZE))
        target_size = (int(raw_size[0]), int(raw_size[1])) if len(raw_size) == 2 else DEFAULT_INPUT_SIZE
        pixel_range = metadata.get("pixel_range", "0_1")

        with Image.open(BytesIO(image_bytes)) as img:
            oriented = ImageOps.exif_transpose(img)
            rgb_image = oriented.convert("RGB").resize(target_size, Image.Resampling.BILINEAR)
            image_array = np.asarray(rgb_image, dtype="float32")
            if pixel_range != "0_255":
                image_array = image_array / 255.0

        batch = np.expand_dims(image_array, axis=0)
        predictions = model.predict(batch, verbose=0)
        scores = np.asarray(predictions[0], dtype="float64")

        if scores.size != len(labels):
            raise ValueError(
                f"Model output size ({scores.size}) does not match label count ({len(labels)})."
            )

        class_indices = metadata.get("class_indices")
        if isinstance(class_indices, dict):
            expected_by_idx = [cls for cls, _ in sorted(class_indices.items(), key=lambda item: int(item[1]))]
            if expected_by_idx != labels:
                raise ValueError("model_metadata.json class_indices does not match crop_labels.json.")

        confidence_threshold = float(metadata.get("confidence_threshold", 0.0) or 0.0)
        ranked_indices = np.argsort(scores)[::-1]
        best_idx = int(ranked_indices[0])
        raw_label = labels[best_idx]
        confidence = float(scores[best_idx])

        knowledge = _load_crop_knowledge()
        crop_key = raw_label.strip().lower().replace(" ", "_")
        metadata_entry = knowledge.get(crop_key, {})

        top_predictions = [
            {
                "raw_label": labels[int(idx)],
                "predicted_crop": knowledge.get(labels[int(idx)].strip().lower().replace(" ", "_"), {}).get(
                    "display_name", labels[int(idx)]
                ),
                "confidence": round(float(scores[int(idx)]) * 100, 2),
            }
            for idx in ranked_indices[:3]
        ]

        if confidence_threshold > 0.0 and confidence < confidence_threshold:
            pct = round(confidence * 100, 2)
            thr_pct = round(confidence_threshold * 100, 2)
            return {
                "model_available": True,
                "status": "unknown",
                "is_unknown": True,
                "predicted_crop": "Unknown / Unsupported Image",
                "raw_label": None,
                "confidence": pct,
                "confidence_threshold": thr_pct,
                "top_predictions": top_predictions,
                "crop_info": None,
                "message": (
                    f"Top confidence ({pct}%) is below the {thr_pct}% threshold. "
                    "The uploaded image does not reliably match a supported vegetable class."
                ),
            }

        return {
            "model_available": True,
            "status": "predicted",
            "is_unknown": False,
            "predicted_crop": metadata_entry.get("display_name", raw_label),
            "raw_label": raw_label,
            "confidence": round(confidence * 100, 2),
            "confidence_threshold": round(confidence_threshold * 100, 2),
            "top_predictions": top_predictions,
            "crop_info": {
                "crop_information": metadata_entry.get(
                    "crop_information",
                    "Detailed agronomic summary for this crop is not yet catalogued.",
                ),
                "soil_preference": metadata_entry.get("soil_preference", "Not catalogued"),
                "growth_duration": metadata_entry.get("growth_duration", "Not catalogued"),
                "cultivation_season": metadata_entry.get("cultivation_season", "Not catalogued"),
                "harvesting_period": metadata_entry.get("harvesting_period", "Not catalogued"),
            },
        }


crop_classifier_service = CropClassifierService()
