from __future__ import annotations

from app.adapters.fixtures import load_fixture
from app.brain.playbooks import find_matching_playbooks, mark_playbook_used
from app.workflows.audit import log_audit_event


def run_event_readiness(event_fixture: str = "scenario_upcoming_yas_event.json", persist: bool = True) -> dict:
    event = load_fixture(event_fixture)
    matches = find_matching_playbooks(event)
    if not matches:
        if persist:
            log_audit_event(
                "readiness_no_match",
                "No prior playbook matched the upcoming event.",
                scenario_id=event.get("id"),
                payload=event,
            )
        return {
            "status": "no_playbook_match",
            "event": event,
            "matched_playbooks": [],
            "readiness_actions": [],
            "explanation": "No prior playbook matched this event.",
        }

    playbook = matches[0]
    if persist:
        mark_playbook_used(playbook["id"])
        log_audit_event(
            "playbook_matched",
            f"Matched future event to playbook: {playbook['name']}",
            scenario_id=event.get("id"),
            payload={"event": event, "playbook": playbook},
        )
        log_audit_event(
            "readiness_draft_created",
            "Created proactive readiness actions from matched playbook.",
            scenario_id=event.get("id"),
            payload={"actions": playbook["recommended_actions_json"]},
        )
    return {
        "status": "playbook_matched",
        "event": event,
        "matched_playbooks": matches,
        "readiness_actions": playbook["recommended_actions_json"],
        "explanation": "Similar to prior Yas Island case — proactive readiness actions drafted from DCT Brain playbook.",
    }
