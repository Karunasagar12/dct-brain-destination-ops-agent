from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from app.adapters.apify import ApifyAdapter
from app.adapters.events import EventsAdapter
from app.adapters.google_maps import GoogleMapsAdapter
from app.adapters.reddit import RedditAdapter
from app.adapters.youtube import YouTubeAdapter
from app.db import init_db, insert, reset_demo_data
from app.workflows.drafting import draft_actions
from app.workflows.scoring import score_case


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _collect_signals() -> list[dict]:
    adapters = [RedditAdapter(), YouTubeAdapter(), ApifyAdapter()]
    signals: list[dict] = []
    for adapter in adapters:
        signals.extend(await adapter.fetch("Yas Island Etihad Arena taxi traffic", limit=10))
    return signals


async def _run_yas_async(persist: bool = True) -> dict:
    init_db()
    if persist:
        reset_demo_data()

    signals = await _collect_signals()
    event = await EventsAdapter().fetch_event_context()
    route = await GoogleMapsAdapter().fetch_route("Etihad Arena", "Corniche Abu Dhabi")

    score = score_case(
        public_signal_count=len(signals),
        public_source_count=len({s["source"] for s in signals}),
        has_event_context=bool(event.get("crowd_driver")),
        route_risk=route["risk"],
        has_weather_risk=False,
    )

    case = {
        "title": "Post-event transport friction at Yas Island",
        "severity": "high" if score["confidence"] >= 0.70 else "medium",
        "confidence": score["confidence"],
        "status": "open",
        "affected_area": "Yas Island / Etihad Arena outbound routes",
        "recommended_owner": "Events Operations / Visitor Experience",
        "created_at": _now(),
    }

    evidence = [
        {
            "type": "event_context",
            "strength": "medium",
            "summary": event["summary"],
            "source": event["source"],
            "raw_json": event,
        },
        {
            "type": "route_delay",
            "strength": "high" if route["risk"] in {"high", "severe"} else "medium",
            "summary": f"{route['route_name']}: {route['traffic_duration_minutes']} min vs {route['normal_duration_minutes']} min baseline (+{route['delay_minutes']} min, {route['risk']} risk).",
            "source": route.get("source", "Google Maps route adapter"),
            "raw_json": route,
        },
    ]

    if persist:
        for signal in signals:
            insert("signals", signal)
        for item in evidence:
            insert("evidence", item)
        case_id = insert("cases", case)
        case["id"] = case_id
    else:
        case["id"] = 1

    actions = draft_actions(case, evidence)
    if persist:
        for action in actions:
            action["id"] = insert("actions", action)

    return {"signals": signals, "event": event, "route": route, "evidence": evidence, "case": case, "drafted_actions": actions, "score": score}


def run_yas_scenario(persist: bool = True) -> dict:
    return asyncio.run(_run_yas_async(persist=persist))
