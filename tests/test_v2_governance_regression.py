from app.brain.lessons import resolve_case
from app.db import init_db, reset_demo_data, update, fetch_all
from app.workflows.destination_ops import run_scenario
from app.workflows.event_readiness import run_event_readiness


def test_no_approved_action_means_no_brain_lesson_or_playbook():
    init_db()
    reset_demo_data()
    result = run_scenario("yas_success", persist=True)
    try:
        resolve_case(result["case"]["id"])
        assert False, "resolve_case should reject unresolved approval"
    except ValueError as exc:
        assert "approved" in str(exc)
    assert fetch_all("brain_lessons") == []
    assert fetch_all("playbooks") == []


def test_rejected_action_does_not_create_positive_playbook():
    init_db()
    reset_demo_data()
    result = run_scenario("yas_success", persist=True)
    update("actions", result["drafted_actions"][0]["id"], status="rejected")
    try:
        resolve_case(result["case"]["id"])
    except ValueError:
        pass
    assert fetch_all("playbooks") == []


def test_prior_playbook_controls_event_readiness_recommendation():
    init_db()
    reset_demo_data()
    assert run_event_readiness(persist=False)["status"] == "no_playbook_match"
    incident = run_scenario("yas_success", persist=True)
    update("actions", incident["drafted_actions"][0]["id"], status="approved")
    resolve_case(incident["case"]["id"])
    assert run_event_readiness(persist=False)["status"] == "playbook_matched"
