from app.workflows.trust import reliability_for_trust, TrustLevel
from app.workflows.scoring import score_case


def test_source_reliability_scores_are_exposed():
    assert reliability_for_trust(TrustLevel.PUBLIC_UNVERIFIED) == 0.25
    assert reliability_for_trust(TrustLevel.OPERATIONAL) == 0.85
    assert reliability_for_trust(TrustLevel.AUTHORITATIVE) == 1.0


def test_reliability_does_not_bypass_public_only_governance_cap():
    result = score_case(public_signal_count=20, public_source_count=5, has_event_context=False, route_risk="normal", weather_risk="normal")
    assert result["confidence"] <= 0.40
    assert result["clamp_reason"] == "public_only_cap"
