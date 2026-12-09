"""Supabase client and persistence helpers for AgriSense AI.

Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY / SUPABASE_KEY from environment
variables. Uses returning="minimal" on inserts so least-privilege anon/publishable
keys do not require public SELECT privileges, and raises PermissionError when
server-only endpoints (/api/users, /api/records/recent) are called without
SUPABASE_SERVICE_ROLE_KEY.
"""

from __future__ import annotations

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

logger = logging.getLogger(__name__)

_PLACEHOLDER_PREFIXES = ("your-", "replace-this", "https://your-project", "paste_your", "paste-your")


def _clean_env(name: str) -> str:
    return (os.getenv(name) or "").strip()


def _resolve_credentials() -> tuple[str, str, str | None]:
    url = _clean_env("SUPABASE_URL")
    for key_var in (
        "SUPABASE_SERVICE_ROLE_KEY",
        "SUPABASE_KEY",
        "SUPABASE_PUBLISHABLE_KEY",
        "SUPABASE_ANON_KEY",
    ):
        key_val = _clean_env(key_var)
        if key_val:
            return url, key_val, key_var
    return url, "", None


def _is_placeholder(value: str) -> bool:
    lowered = value.lower()
    return any(lowered.startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES)


def _sdk_available() -> bool:
    try:
        import supabase  # noqa: F401
        return True
    except ImportError:
        return False


def _is_permission_error(exc: Exception) -> bool:
    msg = str(exc)
    return "42501" in msg or "permission denied" in msg.lower() or "row-level security" in msg.lower()


@lru_cache(maxsize=1)
def _cached_client(url: str, key: str) -> Any:
    from supabase import ClientOptions, create_client
    return create_client(url, key, options=ClientOptions(postgrest_client_timeout=8))


def get_supabase_client() -> Any | None:
    """Return a configured Supabase client, or None when env vars are missing."""
    url, key, _ = _resolve_credentials()
    if not url or not key or _is_placeholder(url) or _is_placeholder(key):
        return None
    if not url.startswith(("https://", "http://")):
        return None
    if not _sdk_available():
        return None
    try:
        return _cached_client(url, key)
    except Exception as exc:
        logger.warning("Failed to initialize Supabase client: %s", exc)
        return None


def get_supabase_status(verify_live: bool = False) -> dict[str, Any]:
    """Return non-sensitive Supabase configuration and connectivity status."""
    url, key, key_var = _resolve_credentials()
    sdk_ok = _sdk_available()
    configured = bool(
        url and key and not _is_placeholder(url) and not _is_placeholder(key)
        and url.startswith(("https://", "http://"))
    )
    status: dict[str, Any] = {
        "sdk_installed": sdk_ok,
        "configured": configured,
        "connected": False,
        "key_env_var": key_var if configured else None,
        "tables": ["users", "crop_records", "advisory_records"],
        "error": None,
    }
    if not sdk_ok:
        status["error"] = "supabase Python package is not installed."
        return status
    if not configured:
        status["error"] = "Set SUPABASE_URL and SUPABASE_KEY in .env to enable persistence."
        return status
    if not verify_live:
        status["client_initialized"] = get_supabase_client() is not None
        return status

    client = get_supabase_client()
    if client is None:
        status["error"] = "Could not initialize Supabase client."
        return status
    try:
        rpc_resp = client.rpc("agrisense_healthcheck").execute()
        tables_ready = bool(rpc_resp.data)
        status["connected"] = tables_ready
        if not tables_ready:
            status["error"] = "One or more required tables (users, crop_records, advisory_records) are missing."
    except Exception as exc:
        if "PGRST202" in str(exc) or "agrisense_healthcheck" in str(exc):
            status["error"] = (
                "agrisense_healthcheck() RPC not found. Run the updated database/supabase_schema.sql in SQL Editor."
            )
        else:
            status["error"] = str(exc)
    return status


def create_user_record(full_name: str, email: str | None = None, region: str | None = None) -> dict[str, Any]:
    """Insert a user profile row into public.users (requires SUPABASE_SERVICE_ROLE_KEY)."""
    client = get_supabase_client()
    if client is None:
        raise RuntimeError("Supabase is not configured.")
    row: dict[str, Any] = {"full_name": full_name.strip()}
    if email and email.strip():
        row["email"] = email.strip().lower()
    if region and region.strip():
        row["region"] = region.strip()
    try:
        resp = client.table("users").insert(row).execute()
        return (resp.data or [{}])[0]
    except Exception as exc:
        if _is_permission_error(exc):
            raise PermissionError(
                "Protected by RLS: creating user records requires SUPABASE_SERVICE_ROLE_KEY on the server."
            ) from exc
        raise


def save_crop_record(
    *,
    file_meta: dict[str, Any],
    prediction: dict[str, Any],
    user_id: str | None = None,
) -> bool:
    """Persist an AI crop identification result if Supabase is connected."""
    client = get_supabase_client()
    if client is None:
        return False
    row: dict[str, Any] = {
        "image_filename": file_meta.get("filename", "unknown"),
        "image_format": file_meta.get("format"),
        "predicted_crop": prediction.get("predicted_crop", ""),
        "raw_label": prediction.get("raw_label"),
        "confidence": float(prediction.get("confidence") or 0.0),
        "top_predictions": prediction.get("top_predictions") or [],
        "model_architecture": (prediction.get("crop_info") or {}).get("model_architecture") or "MobileNetV2",
    }
    if user_id:
        row["user_id"] = user_id
    try:
        client.table("crop_records").insert(row, returning="minimal").execute()
        return True
    except Exception as exc:
        logger.warning("Unable to store crop_records row in Supabase: %s", exc)
        return False


def save_advisory_record(
    *,
    advisory: dict[str, Any],
    user_id: str | None = None,
) -> bool:
    """Persist a rule-based advisory request summary if Supabase is connected."""
    client = get_supabase_client()
    if client is None:
        return False
    inputs = advisory.get("inputs") or {}
    row: dict[str, Any] = {
        "crop": inputs.get("crop", ""),
        "growth_stage": inputs.get("growth_stage", ""),
        "soil_type": inputs.get("soil_type", ""),
        "moisture_condition": inputs.get("moisture_condition", ""),
        "recommendation_type": advisory.get("recommendation_type", "rule_based"),
        "applied_rules": advisory.get("applied_rules") or [],
    }
    if user_id:
        row["user_id"] = user_id
    try:
        client.table("advisory_records").insert(row, returning="minimal").execute()
        return True
    except Exception as exc:
        logger.warning("Unable to store advisory_records row in Supabase: %s", exc)
        return False


def fetch_recent_records(limit: int = 10) -> dict[str, Any]:
    """Fetch recent crop_records and advisory_records (requires SUPABASE_SERVICE_ROLE_KEY)."""
    client = get_supabase_client()
    if client is None:
        raise RuntimeError("Supabase is not configured.")
    safe_limit = max(1, min(int(limit), 50))
    try:
        crops = (
            client.table("crop_records")
            .select("id,image_filename,predicted_crop,confidence,created_at")
            .order("created_at", desc=True)
            .limit(safe_limit)
            .execute()
        ).data or []
        advisories = (
            client.table("advisory_records")
            .select("id,crop,growth_stage,soil_type,moisture_condition,recommendation_type,created_at")
            .order("created_at", desc=True)
            .limit(safe_limit)
            .execute()
        ).data or []
        return {
            "crop_records": crops,
            "advisory_records": advisories,
        }
    except Exception as exc:
        if _is_permission_error(exc):
            raise PermissionError(
                "Protected by RLS: reading recent records requires SUPABASE_SERVICE_ROLE_KEY on the server."
            ) from exc
        raise
