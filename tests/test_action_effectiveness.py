from app.brain.lessons import resolve_case
from app.brain.playbooks import update_effectiveness
from app.db import fetch_all, init_db, reset_demo_data, update
from app.workflows.destination_ops import run_scenario


def test_playbook_effectiveness_can_be_recorded_manually():
    init_db()
    reset_demo_data()
    result = run_scenario("yas_success", persist=True)
    update("actions", result["drafted_actions"][0]["id"], status="approved")
    resolve_case(result["case"]["id"])
    playbook = fetch_all("playbooks")[0]

    updated = update_effectiveness(
        playbook["id"],
        observed_outcome="Taxi-related comments dropped in follow-up event sample.",
        effectiveness_score=0.8,
        reuse_recommendation="reuse",
    )

    assert updated["effectiveness_score"] == 0.8
    assert updated["reuse_recommendation"] == "reuse"
