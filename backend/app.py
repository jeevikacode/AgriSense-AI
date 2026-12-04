import os
from pathlib import Path
import sys

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.advisory import advisory_bp  # noqa: E402
from backend.crop_identification import crop_id_bp  # noqa: E402
from backend.supabase_client import (  # noqa: E402
    create_user_record,
    fetch_recent_records,
    get_supabase_status,
)

FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024  # 6 MB hard ceiling above 5 MB file rule
app.register_blueprint(crop_id_bp)
app.register_blueprint(advisory_bp)


@app.get("/")
def home():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/crop-identification")
def crop_identification_page():
    return send_from_directory(FRONTEND_DIR, "crop-identification.html")


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "project": "AgriSense AI",
        "supabase": get_supabase_status(verify_live=False),
    })


@app.get("/api/supabase/status")
def supabase_status():
    return jsonify(get_supabase_status(verify_live=True))


@app.post("/api/users")
def create_user():
    payload = request.get_json(silent=True) or {}
    full_name = (payload.get("full_name") or "").strip()
    if not full_name:
        return jsonify({
            "status": "validation_error",
            "error": "full_name is required.",
        }), 400
    try:
        user = create_user_record(
            full_name=full_name,
            email=payload.get("email"),
            region=payload.get("region"),
        )
        return jsonify({"status": "ok", "user": user}), 201
    except PermissionError as exc:
        return jsonify({"status": "forbidden", "error": str(exc)}), 403
    except RuntimeError as exc:
        return jsonify({"status": "unavailable", "error": str(exc)}), 503
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500


@app.get("/api/records/recent")
def recent_records():
    limit = request.args.get("limit", default=10, type=int)
    try:
        records = fetch_recent_records(limit=limit)
        return jsonify({"status": "ok", **records})
    except PermissionError as exc:
        return jsonify({"status": "forbidden", "error": str(exc)}), 403
    except RuntimeError as exc:
        return jsonify({"status": "unavailable", "error": str(exc)}), 503
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500


@app.errorhandler(413)
def payload_too_large(_error):
    return jsonify({
        "status": "validation_error",
        "error": "Uploaded file exceeds the 5 MB maximum upload limit.",
    }), 413


if __name__ == "__main__":
    debug_flag = os.getenv("FLASK_DEBUG", "true").strip().lower() in {"1", "true", "yes"}
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=debug_flag)
