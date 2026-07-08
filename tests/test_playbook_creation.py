from app.brain.lessons import resolve_case
from app.db import fetch_all, init_db, reset_demo_data, update
from app.workflows.destination_ops import run_scenario


def test_resolved_yas_case_creates_structured_playbook():
    init_db()
    reset_demo_data()
    result = run_scenario("yas_success", persist=True)
    update("actions", result["drafted_actions"][0]["id"], status="approved")

    resolved = resolve_case(result["case"]["id"])

    playbooks = fetch_all("playbooks")
    assert len(playbooks) == 1
    playbook = playbooks[0]
    assert "Yas Island" in playbook["name"]
    assert playbook["trigger_conditions_json"]["venue"] == "Etihad Arena"
    assert "Prepare pickup-zone FAQ" in playbook["recommended_actions_json"]
    assert "event calendar" in playbook["evidence_required_json"]
    assert resolved["playbook"]["id"] == playbook["id"]
