from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from app.adapters.fixtures import load_fixture
from app.db import fetch_all, init_db, insert, reset_demo_data
from app.workflows.audit import log_audit_event
from app.workflows.drafting import draft_actions
from app.workflows.scoring import classify_delay, confidence_timeline, score_case
from app.workflows.trust import reliability_for_trust, tag_trust

CASE_OPEN_THRESHOLD = 0.70
SCENARIO_FILES = {
    "yas_success": "scenario_yas_success.json",
    "yas_no_maps_delay": "scenario_yas_no_maps_delay.json",
    "public_spike_no_corroboration": "scenario_public_spike_no_corroboration.json",
    "outdoor_heat_risk": "scenario_outdoor_heat_risk.json",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_signals(raw_signals: list[dict]) -> list[dict]:
    normalized = []
    for raw in raw_signals:
        trust = tag_trust(raw.get("source_type", raw.get("source", "public_forum")))
        normalized.append({**raw, "trust_level": trust.value, "reliability": reliability_for_trust(trust)})
    return normalized


def _normalize_route(raw: dict) -> dict:
    normal = int(raw.get("normal_duration_minutes", 0))
    traffic = int(raw.get("traffic_duration_minutes", normal))
    delay = traffic - normal
    ratio = round(traffic / normal, 2) if normal else 1.0
    return {
        **raw,
        "delay_minutes": delay,
        "delay_ratio": ratio,
        "risk": classify_delay(delay, ratio),
        "trust_level": "operational",
        "reliability": 0.85,
    }


def _normalize_event(raw: dict) -> dict:
    return {**raw, "trust_level": "operational", "reliability": 0.85}


def _normalize_weather(raw: dict) -> dict:
    return {**raw, "trust_level": "operational", "reliability": 0.85}


def _evidence_for(event: dict, route: dict, weather: dict) -> list[dict]:
    evidence: list[dict] = []
    if event.get("crowd_driver"):
        evidence.append(
            {
                "type": "event_context",
                "strength": "medium",
                "summary": event["summary"],
                "source": event["source"],
                "raw_json": event,
            }
        )
    if route.get("risk") in {"moderate", "high", "severe"}:
        evidence.append(
            {
                "type": "route_delay",
                "strength": "high" if route["risk"] in {"high", "severe"} else "medium",
                "summary": f"{route['route_name']}: {route['traffic_duration_minutes']} min vs {route['normal_duration_minutes']} min baseline (+{route['delay_minutes']} min, {route['risk']} risk).",
                "source": route.get("source", "Google Maps route adapter"),
                "raw_json": route,
            }
        )
    if weather.get("heat_risk") in {"moderate", "high", "severe"}:
        evidence.append(
            {
                "type": "weather_heat_risk",
                "strength": "high" if weather["heat_risk"] in {"high", "severe"} else "medium",
                "summary": weather.get("summary", f"Weather risk is {weather['heat_risk']} for {weather.get('location', 'the area')}"),
                "source": weather.get("source", "weather adapter"),
                "raw_json": weather,
            }
        )
    return evidence


def _find_brain_references(scenario: dict) -> list[dict]:
    lessons = fetch_all("brain_lessons")
    area = scenario.get("affected_area", "").lower()
    refs = []
    for lesson in lessons:
        text = lesson.get("lesson_text", "")
        if "yas island" in text.lower() and "yas island" in area:
            refs.append(
                {
                    "lesson_id": lesson["id"],
                    "reference": "Similar to prior Yas Island case — applying stored DCT Brain lesson.",
                    "lesson_text": text,
                }
            )
    return refs


async def _run_scenario_async(scenario_id: str, persist: bool = True, reset: bool = True) -> dict:
    if scenario_id not in SCENARIO_FILES:
        raise ValueError(f"unknown scenario: {scenario_id}")
    init_db()
    if persist and reset:
        # Preserve lessons so repeat runs can demonstrate cross-run learning.
        reset_demo_data(preserve_lessons=True)

    scenario = load_fixture(SCENARIO_FILES[scenario_id])
    signals = _normalize_signals(load_fixture(scenario["signals_file"]))
    if persist:
        log_audit_event("signals_collected", f"Collected {len(signals)} public signals.", scenario_id=scenario_id, payload={"count": len(signals)})
        log_audit_event("trust_tagged", "Tagged public signals as unverified before corroboration.", scenario_id=scenario_id, payload={"trust_levels": sorted({s["trust_level"] for s in signals})})
    event = _normalize_event(scenario["event"])
    route = _normalize_route(scenario["route"])
    weather = _normalize_weather(scenario.get("weather", {"heat_risk": "normal"}))
    public_source_count = len({s["source"] for s in signals})

    score = score_case(
        public_signal_count=len(signals),
        public_source_count=public_source_count,
        has_event_context=bool(event.get("crowd_driver")),
        route_risk=route["risk"],
        weather_risk=weather.get("heat_risk", "normal"),
    )
    timeline = confidence_timeline(
        public_signal_count=len(signals),
        public_source_count=public_source_count,
        has_event_context=bool(event.get("crowd_driver")),
        route_risk=route["risk"],
        weather_risk=weather.get("heat_risk", "normal"),
    )
    evidence = _evidence_for(event, route, weather)
    if persist:
        log_audit_event("evidence_correlated", f"Correlated {len(evidence)} operational evidence item(s).", scenario_id=scenario_id, payload={"evidence_types": [e["type"] for e in evidence], "score": score})
    brain_references = _find_brain_references(scenario)

    outcome = {
        "status": "insufficient_corroboration",
        "message": "Insufficient corroboration: public signals did not have enough operational evidence to open a governed case.",
    }
    case = None
    actions: list[dict] = []

    if score["confidence"] >= CASE_OPEN_THRESHOLD and score["has_operational_corroboration"]:
        owner = scenario["base_owner"]
        priority_note = "normal"
        if brain_references:
            owner = f"{owner} (pre-assigned from DCT Brain lesson)"
            priority_note = "boosted_by_brain_memory"
        case = {
            "title": "Post-event transport friction at Yas Island" if scenario_id.startswith("yas") else scenario["title"],
            "severity": "high" if score["confidence"] >= 0.70 else "medium",
            "confidence": score["confidence"],
            "status": "open",
            "affected_area": scenario["affected_area"],
            "recommended_owner": owner,
            "created_at": _now(),
            "priority_note": priority_note,
        }
        outcome = {
            "status": "case_opened",
            "message": "Operational corroboration met the governance threshold; a governed case was opened.",
        }
    elif persist:
        log_audit_event("case_refused", "Insufficient corroboration; no governed case opened.", scenario_id=scenario_id, payload={"score": score})

    if persist:
        for signal in signals:
            insert("signals", signal)
        for item in evidence:
            insert("evidence", item)
        if case:
            case_id = insert("cases", {k: v for k, v in case.items() if k != "priority_note"})
            case["id"] = case_id
            log_audit_event("case_opened", f"Opened case: {case['title']}", case_id=case_id, scenario_id=scenario_id, payload={"case": case, "score": score})
    elif case:
        case["id"] = 1

    if case:
        actions = draft_actions(case, evidence)
        for action in actions:
            action["evidence_trail"] = [item["summary"] for item in evidence]
            action["trust_badges"] = ["public_unverified", "corroborated", "drafted"]
        if persist:
            for action in actions:
                action["id"] = insert("actions", {k: v for k, v in action.items() if k not in {"evidence_trail", "trust_badges"}})
            log_audit_event("actions_drafted", f"Drafted {len(actions)} action(s) for approval.", case_id=case.get("id"), scenario_id=scenario_id, payload={"action_types": [a["action_type"] for a in actions]})

    return {
        "scenario": {"id": scenario_id, "title": scenario["title"]},
        "signals": signals,
        "event": event,
        "route": route,
        "weather": weather,
        "evidence": evidence,
        "case": case,
        "drafted_actions": actions,
        "score": score,
        "confidence_timeline": timeline,
        "outcome": outcome,
        "brain_references": brain_references,
    }


def run_scenario(scenario_id: str, persist: bool = True, reset: bool = True) -> dict:
    return asyncio.run(_run_scenario_async(scenario_id, persist=persist, reset=reset))


def run_yas_scenario(persist: bool = True) -> dict:
    return run_scenario("yas_success", persist=persist)
