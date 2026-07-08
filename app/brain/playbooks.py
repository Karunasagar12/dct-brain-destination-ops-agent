from __future__ import annotations

from datetime import datetime, timezone

from app.db import fetch_all, insert, update


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_playbook_from_case(case: dict, route: dict, approved_actions: list[dict]) -> dict:
    existing = next((p for p in list_playbooks() if p.get("name") == "Yas Island post-event mobility playbook"), None)
    if existing:
        return existing
    delay_threshold = 20 if int(route.get("delay_minutes", 20)) >= 20 else 10
    payload = {
        "name": "Yas Island post-event mobility playbook",
        "source_case_id": case.get("id"),
        "trigger_conditions_json": {
            "area": "Yas Island",
            "venue": "Etihad Arena",
            "event_end_after": "22:00",
            "route_delay_minutes_gte": delay_threshold,
        },
        "recommended_actions_json": [
            "Prepare pickup-zone FAQ",
            "Notify hotel concierge teams",
            "Monitor outbound routes for 2 hours",
            "Prepare executive readiness note",
        ],
        "owner": "Events Operations / Visitor Experience",
        "evidence_required_json": ["event calendar", "route delay", "historical prior or public signal spike"],
        "expected_outcome": "Reduce repeated visitor confusion around post-event pickup and hotel return trips.",
        "observed_outcome": None,
        "effectiveness_score": None,
        "reuse_recommendation": None,
        "created_at": _now(),
        "last_used_at": None,
        "reuse_count": 0,
    }
    playbook_id = insert("playbooks", payload)
    return {"id": playbook_id, **payload}


def list_playbooks() -> list[dict]:
    return fetch_all("playbooks")


def find_matching_playbooks(event: dict) -> list[dict]:
    matches = []
    venue = (event.get("venue") or "").lower()
    area = (event.get("area") or "").lower()
    for playbook in list_playbooks():
        trigger = playbook.get("trigger_conditions_json", {})
        if trigger.get("venue", "").lower() in venue or trigger.get("area", "").lower() in area:
            matches.append(playbook)
    return matches


def mark_playbook_used(playbook_id: int) -> None:
    playbook = next((p for p in list_playbooks() if p["id"] == playbook_id), None)
    if playbook:
        update("playbooks", playbook_id, last_used_at=_now(), reuse_count=int(playbook.get("reuse_count", 0)) + 1)


def update_effectiveness(playbook_id: int, observed_outcome: str, effectiveness_score: float, reuse_recommendation: str) -> dict:
    update(
        "playbooks",
        playbook_id,
        observed_outcome=observed_outcome,
        effectiveness_score=effectiveness_score,
        reuse_recommendation=reuse_recommendation,
    )
    return next(p for p in list_playbooks() if p["id"] == playbook_id)
