from app.brain.lessons import resolve_case
from app.db import init_db, reset_demo_data, update
from app.workflows.audit import list_audit_events
from app.workflows.destination_ops import run_scenario
from app.workflows.event_readiness import run_event_readiness


def test_yas_success_writes_replayable_audit_events():
    init_db()
    reset_demo_data()
    result = run_scenario("yas_success", persist=True)
    update("actions", result["drafted_actions"][0]["id"], status="approved")
    resolve_case(result["case"]["id"])

    event_types = [e["event_type"] for e in list_audit_events()]
    for expected in ["signals_collected", "trust_tagged", "evidence_correlated", "case_opened", "actions_drafted", "brain_lesson_written", "playbook_created"]:
        assert expected in event_types


def test_event_readiness_logs_playbook_match():
    init_db()
    reset_demo_data()
    incident = run_scenario("yas_success", persist=True)
    update("actions", incident["drafted_actions"][0]["id"], status="approved")
    resolve_case(incident["case"]["id"])
    run_event_readiness(persist=True)

    event_types = [e["event_type"] for e in list_audit_events()]
    assert "playbook_matched" in event_types
    assert "readiness_draft_created" in event_types
