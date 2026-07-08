from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.db import fetch_all, insert


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def log_audit_event(
    event_type: str,
    summary: str,
    *,
    case_id: int | None = None,
    scenario_id: str | None = None,
    payload: dict[str, Any] | None = None,
) -> int:
    return insert(
        "audit_events",
        {
            "case_id": case_id,
            "scenario_id": scenario_id,
            "event_type": event_type,
            "summary": summary,
            "payload_json": payload or {},
            "created_at": _now(),
        },
    )


def list_audit_events(case_id: int | None = None, scenario_id: str | None = None) -> list[dict]:
    events = fetch_all("audit_events")
    if case_id is not None:
        events = [e for e in events if e.get("case_id") == case_id]
    if scenario_id is not None:
        events = [e for e in events if e.get("scenario_id") == scenario_id]
    return events
