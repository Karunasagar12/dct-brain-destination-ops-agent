from app.brain.lessons import resolve_case
from app.db import init_db, reset_demo_data, update
from app.workflows.destination_ops import run_scenario
from app.workflows.event_readiness import run_event_readiness


def test_event_readiness_has_no_match_without_prior_playbook():
    init_db()
    reset_demo_data()
    result = run_event_readiness(persist=False)
    assert result["status"] == "no_playbook_match"
    assert result["readiness_actions"] == []


def test_event_readiness_retrieves_prior_yas_playbook():
    init_db()
    reset_demo_data()
    incident = run_scenario("yas_success", persist=True)
    update("actions", incident["drafted_actions"][0]["id"], status="approved")
    resolve_case(incident["case"]["id"])

    readiness = run_event_readiness(persist=True)

    assert readiness["status"] == "playbook_matched"
    assert readiness["matched_playbooks"]
    assert "Yas Island" in readiness["matched_playbooks"][0]["name"]
    assert "Prepare pickup-zone FAQ" in readiness["readiness_actions"]
    assert "Similar to prior Yas Island case" in readiness["explanation"]
