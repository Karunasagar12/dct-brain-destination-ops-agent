from fastapi.testclient import TestClient
from app.main import app


def test_all_three_scenarios_are_runnable_from_api():
    client = TestClient(app)
    for scenario_id in ["yas_success", "public_spike_no_corroboration", "outdoor_heat_risk"]:
        response = client.post(f"/demo/run-scenario/{scenario_id}")
        assert response.status_code == 200
        payload = response.json()
        assert payload["scenario"]["id"] == scenario_id
        assert "confidence_timeline" in payload


def test_refusal_api_returns_insufficient_corroboration():
    client = TestClient(app)
    response = client.post("/demo/run-scenario/public_spike_no_corroboration")
    payload = response.json()
    assert payload["case"] is None
    assert payload["drafted_actions"] == []
    assert payload["outcome"]["status"] == "insufficient_corroboration"
