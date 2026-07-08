from __future__ import annotations


def route_risk_points(route_risk: str) -> float:
    risk = (route_risk or "normal").lower()
    if risk in {"high", "severe"}:
        return 0.30
    if risk == "moderate":
        return 0.15
    return 0.0


def level_for_confidence(confidence: float) -> str:
    if confidence >= 0.85:
        return "high_confidence"
    if confidence >= 0.70:
        return "high"
    if confidence >= 0.45:
        return "medium"
    return "monitor"


def score_case(
    *,
    public_signal_count: int,
    public_source_count: int,
    has_event_context: bool,
    route_risk: str,
    has_weather_risk: bool,
) -> dict:
    confidence = 0.0
    if public_signal_count >= 3:
        confidence += 0.25
    if public_source_count >= 2:
        confidence += 0.15
    if has_event_context:
        confidence += 0.20
    confidence += route_risk_points(route_risk)
    if has_weather_risk:
        confidence += 0.10

    # Governance caps: public chatter must not become an operational action alone.
    if not has_event_context and route_risk_points(route_risk) == 0 and not has_weather_risk:
        confidence = min(confidence, 0.40)
    elif has_event_context and route_risk_points(route_risk) == 0:
        confidence = min(confidence, 0.65)

    confidence = min(round(confidence, 2), 0.95)
    return {"confidence": confidence, "case_level": level_for_confidence(confidence)}


def classify_delay(delay_minutes: int, delay_ratio: float | None = None) -> str:
    if delay_minutes >= 40:
        return "severe"
    if delay_minutes >= 20:
        return "high"
    if delay_minutes >= 10:
        return "moderate"
    return "normal"
