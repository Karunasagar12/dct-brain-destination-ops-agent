from __future__ import annotations

from datetime import datetime, timezone

from app.brain.memory import build_lesson_from_case
from app.brain.playbooks import create_playbook_from_case
from app.db import fetch_all, get, insert, update
from app.workflows.audit import log_audit_event


def list_lessons() -> list[dict]:
    return fetch_all("brain_lessons")


def resolve_case(case_id: int) -> dict:
    case = get("cases", case_id)
    if not case:
        raise ValueError("case not found")
    actions = [a for a in fetch_all("actions") if a.get("case_id") == case_id]
    approved_actions = [a for a in actions if a["status"] == "approved"]
    if not approved_actions:
        raise ValueError("at least one action must be approved before Brain write-back")
    route_evidence = next((e for e in fetch_all("evidence") if e["type"] == "route_delay"), None)
    raw_route = route_evidence.get("raw_json", {}) if route_evidence else {"delay_minutes": 20, "risk": "high"}
    lesson = build_lesson_from_case(case, raw_route)
    payload = {
        "case_id": case_id,
        "lesson_text": lesson["lesson_text"],
        "trigger_conditions_json": lesson["trigger_conditions"],
        "future_use": lesson["future_use"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "reused_count": 0,
    }
    lesson_id = insert("brain_lessons", payload)
    log_audit_event("brain_lesson_written", "Resolved case wrote a reusable DCT Brain lesson.", case_id=case_id, payload=payload)
    playbook = create_playbook_from_case(case, raw_route, approved_actions)
    log_audit_event("playbook_created", f"Created playbook: {playbook['name']}", case_id=case_id, payload=playbook)
    update("cases", case_id, status="resolved")
    return {"id": lesson_id, **payload, "playbook": playbook}
