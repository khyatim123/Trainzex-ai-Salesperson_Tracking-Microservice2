from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

users: dict[str, dict[str, Any]] = {}
companies: dict[str, dict[str, Any]] = {}
shifts: dict[str, dict[str, Any]] = {}
tracking_state: dict[str, dict[str, Any]] = {}
location_history: list[dict[str, Any]] = []
password_reset_tokens: dict[str, dict[str, Any]] = {}
refresh_tokens: dict[str, dict[str, Any]] = {}
revoked_refresh_tokens: set[str] = set()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
