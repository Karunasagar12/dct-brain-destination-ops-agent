from __future__ import annotations


def route_risk_points(route_risk: str) -> float:
    risk = (route_risk or "normal").lower()
    if risk in {"high", "severe"}:
        return 0.30
    if risk == "moderate":
        return 0.15
    return 0.0


def weather_risk_points(weather_risk: str | bool | None) -> float:
    if isinstance(weather_risk, bool):
        return 0.30 if weather_risk else 0.0
    risk = (weather_risk or "normal").lower()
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
    weather_risk: str | bool | None = "normal",
    has_weather_risk: bool | None = None,
) -> dict:
    """Compute inspectable deterministic case confidence from evidence state.

    Ladder:
    - public signals only are capped at <= 0.40;
    - public + event context is capped at <= 0.65 unless operational corroboration exists;
    - public + event + high Maps or high weather evidence can exceed 0.85.
    """
    if has_weather_risk is not None:
        weather_risk = "high" if has_weather_risk else "normal"

    components = []
    confidence = 0.0

    if public_signal_count >= 3:
        confidence += 0.25
        components.append({"name": "public_signal_spike", "value": 0.25})
    if public_source_count >= 2:
        confidence += 0.15
        components.append({"name": "cross_source_public_agreement", "value": 0.15})
    if has_event_context:
        confidence += 0.20
        components.append({"name": "event_context", "value": 0.20})

    route_points = route_risk_points(route_risk)
    if route_points:
        confidence += route_points
        components.append({"name": "maps_route_delay", "value": route_points})

    weather_points = weather_risk_points(weather_risk)
    if weather_points:
        confidence += weather_points
        components.append({"name": "weather_heat_risk", "value": weather_points})

    has_operational_corroboration = route_points > 0 or weather_points > 0
    clamp = 0.95
    clamp_reason = "full_evidence"
    if not has_event_context and not has_operational_corroboration:
        clamp = 0.40
        clamp_reason = "public_only_cap"
    elif has_event_context and not has_operational_corroboration:
        clamp = 0.65
        clamp_reason = "public_plus_event_cap"

    confidence = min(round(confidence, 2), clamp)
    return {
        "confidence": confidence,
        "case_level": level_for_confidence(confidence),
        "components": components,
        "clamp": clamp,
        "clamp_reason": clamp_reason,
        "has_operational_corroboration": has_operational_corroboration,
    }


def confidence_timeline(
    *,
    public_signal_count: int,
    public_source_count: int,
    has_event_context: bool,
    route_risk: str,
    weather_risk: str | bool | None = "normal",
) -> list[dict]:
    public = score_case(
        public_signal_count=public_signal_count,
        public_source_count=public_source_count,
        has_event_context=False,
        route_risk="normal",
        weather_risk="normal",
    )
    event = score_case(
        public_signal_count=public_signal_count,
        public_source_count=public_source_count,
        has_event_context=has_event_context,
        route_risk="normal",
        weather_risk="normal",
    )
    full = score_case(
        public_signal_count=public_signal_count,
        public_source_count=public_source_count,
        has_event_context=has_event_context,
        route_risk=route_risk,
        weather_risk=weather_risk,
    )
    return [
        {"stage": "Public signal spike", "confidence": public["confidence"], "status": "public_unverified"},
        {"stage": "Event context", "confidence": event["confidence"], "status": "partially_corroborated" if has_event_context else "not_corroborated"},
        {"stage": "Operational corroboration", "confidence": full["confidence"], "status": "corroborated" if full["has_operational_corroboration"] else "insufficient_corroboration"},
    ]


def classify_delay(delay_minutes: int, delay_ratio: float | None = None) -> str:
    if delay_minutes >= 40:
        return "severe"
    if delay_minutes >= 20:
        return "high"
    if delay_minutes >= 10:
        return "moderate"
    return "normal"
