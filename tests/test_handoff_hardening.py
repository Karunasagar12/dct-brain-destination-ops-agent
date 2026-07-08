from app.db import fetch_all, init_db, reset_demo_data, insert, update
from app.brain.lessons import resolve_case
from app.workflows.destination_ops import run_scenario


def test_maps_delay_removed_caps_confidence_and_does_not_open_case():
    result = run_scenario("yas_no_maps_delay", persist=False)
    assert result["score"]["confidence"] <= 0.65
    assert result["case"] is None
    assert result["drafted_actions"] == []
    assert result["outcome"]["status"] == "insufficient_corroboration"


def test_full_yas_evidence_opens_high_confidence_case():
    result = run_scenario("yas_success", persist=False)
    assert result["score"]["confidence"] > 0.85
    assert result["case"] is not None
    assert result["case"]["status"] == "open"
    assert len(result["drafted_actions"]) == 3


def test_refusal_public_spike_without_corroboration_creates_no_case_or_actions():
    result = run_scenario("public_spike_no_corroboration", persist=True)
    assert result["score"]["confidence"] <= 0.40
    assert result["case"] is None
    assert result["drafted_actions"] == []
    assert result["outcome"]["status"] == "insufficient_corroboration"
    assert "insufficient corroboration" in result["outcome"]["message"].lower()
    assert fetch_all("cases") == []
    assert fetch_all("actions") == []


def test_second_related_run_retrieves_brain_lesson_and_changes_outcome():
    init_db()
    reset_demo_data()
    first = run_scenario("yas_success", persist=True)
    action_id = first["drafted_actions"][0]["id"]
    update("actions", action_id, status="approved")
    lesson = resolve_case(first["case"]["id"])
    assert "Yas Island" in lesson["lesson_text"]

    warm = run_scenario("yas_success", persist=False, reset=False)
    assert warm["brain_references"]
    assert "similar to prior yas island case" in warm["brain_references"][0]["reference"].lower()
    assert warm["case"]["recommended_owner"] != first["case"]["recommended_owner"]

    reset_demo_data()
    cold = run_scenario("yas_success", persist=False)
    assert cold["brain_references"] == []
    assert cold["case"]["recommended_owner"] != warm["case"]["recommended_owner"]


def test_weather_heat_risk_scenario_opens_case_and_drafts_actions():
    result = run_scenario("outdoor_heat_risk", persist=False)
    assert result["score"]["confidence"] > 0.85
    assert result["case"] is not None
    assert result["case"]["affected_area"] == "Outdoor cultural event / visitor comfort zone"
    assert len(result["drafted_actions"]) == 3
