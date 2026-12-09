"""Flask blueprint and upload validation for Module 1: AI Crop Identification."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from backend.supabase_client import save_crop_record
from machine_learning.crop_classifier import crop_classifier_service

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/jpg", "image/png"}
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB

crop_id_bp = Blueprint("crop_identification", __name__)


def _detect_image_format(data: bytes) -> str | None:
    """Verify binary signature (magic bytes) for JPEG and PNG files."""
    if data.startswith(b"\xff\xd8\xff"):
        return "JPEG"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "PNG"
    return None


def _validate_uploaded_image() -> Tuple[bytes | None, dict | None, tuple | None]:
    """Validate uploaded multipart file field, extension, size, and binary header."""
    if "image" not in request.files:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "No image file provided. Use the 'image' form field.",
            }),
            400,
        )

    uploaded_file = request.files["image"]
    original_name = (uploaded_file.filename or "").strip()
    if not original_name:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "No file selected. Please choose a JPG, JPEG, or PNG image.",
            }),
            400,
        )

    safe_name = secure_filename(original_name)
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "Unsupported file type. Only JPG, JPEG, and PNG images are allowed.",
            }),
            400,
        )

    mimetype = (uploaded_file.mimetype or "").lower()
    if mimetype and mimetype not in ALLOWED_MIME_TYPES:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "Invalid MIME type. Please upload a valid JPG, JPEG, or PNG image.",
            }),
            400,
        )

    # Read up to MAX_IMAGE_BYTES + 1 to enforce size limit safely without trusting headers alone.
    image_bytes = uploaded_file.stream.read(MAX_IMAGE_BYTES + 1)
    if not image_bytes:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "Uploaded file is empty.",
            }),
            400,
        )

    if len(image_bytes) > MAX_IMAGE_BYTES:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "File exceeds the 5 MB maximum upload size.",
            }),
            413,
        )

    detected_format = _detect_image_format(image_bytes)
    if detected_format is None:
        return None, None, (
            jsonify({
                "status": "validation_error",
                "error": "File content does not match a valid JPEG or PNG image.",
            }),
            400,
        )

    file_meta = {
        "filename": safe_name or original_name,
        "format": detected_format,
        "size_bytes": len(image_bytes),
    }
    return image_bytes, file_meta, None


@crop_id_bp.get("/api/crop-identification/status")
def crop_identification_status():
    """Return current availability of the crop identification AI model."""
    status = crop_classifier_service.get_status()
    return jsonify({
        **status,
        "allowed_extensions": sorted(ext.lstrip(".").upper() for ext in ALLOWED_EXTENSIONS),
        "max_file_size_mb": MAX_IMAGE_BYTES // (1024 * 1024),
    })


@crop_id_bp.post("/api/crop-identification")
def identify_crop():
    """Validate uploaded crop image and return real inference or honest unavailable status."""
    image_bytes, file_meta, error_response = _validate_uploaded_image()
    if error_response is not None:
        return error_response

    try:
        result = crop_classifier_service.predict(image_bytes)
    except (OSError, ValueError) as exc:
        return jsonify({
            "status": "processing_error",
            "error": f"Unable to process the uploaded image: {exc}",
        }), 400

    user_id = (request.form.get("user_id") or "").strip() or None
    db_saved = False
    if result.get("model_available") and result.get("status") == "predicted":
        db_saved = save_crop_record(file_meta=file_meta, prediction=result, user_id=user_id)

    payload = {
        **result,
        "uploaded_file": file_meta,
        "db_saved": db_saved,
    }

    http_status = 200 if result.get("model_available") else 503
    return jsonify(payload), http_status
