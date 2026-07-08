from app.workflows.scoring import score_case


def test_public_only_case_confidence_is_capped():
    result = score_case(public_signal_count=10, public_source_count=2, has_event_context=False, route_risk="normal", has_weather_risk=False)
    assert result["confidence"] <= 0.40
    assert result["case_level"] == "monitor"


def test_public_and_event_case_capped_below_high_confidence():
    result = score_case(public_signal_count=10, public_source_count=2, has_event_context=True, route_risk="normal", has_weather_risk=False)
    assert result["confidence"] <= 0.65


def test_yas_case_reaches_high_confidence_with_maps_delay():
    result = score_case(public_signal_count=10, public_source_count=3, has_event_context=True, route_risk="high", weather_risk="normal")
    assert result["confidence"] >= 0.85
    assert result["case_level"] == "high_confidence"


def test_weather_heat_risk_can_corroborate_without_maps_delay():
    result = score_case(public_signal_count=10, public_source_count=3, has_event_context=True, route_risk="normal", weather_risk="high")
    assert result["confidence"] >= 0.85
    assert result["case_level"] == "high_confidence"
