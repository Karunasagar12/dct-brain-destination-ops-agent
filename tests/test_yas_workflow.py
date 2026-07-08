from app.workflows.destination_ops import run_yas_scenario


def test_yas_workflow_creates_case_and_drafts_actions():
    result = run_yas_scenario(persist=False)
    case = result["case"]
    assert case["title"] == "Post-event transport friction at Yas Island"
    assert case["confidence"] >= 0.85
    assert case["severity"] == "high"
    assert len(result["drafted_actions"]) == 3
    assert all(action["status"] == "drafted" for action in result["drafted_actions"])
    assert all(signal["trust_level"] == "public_unverified" for signal in result["signals"])
