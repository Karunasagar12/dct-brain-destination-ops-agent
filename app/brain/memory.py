from __future__ import annotations


def build_lesson_from_case(case: dict, route: dict) -> dict:
    delay = int(route.get("delay_minutes", 20))
    threshold = 20 if delay >= 20 else 10
    lesson_text = (
        "For major Yas Island events ending after 10 PM, check outbound route delays "
        f"and prepare pickup-zone guidance if delay exceeds {threshold} minutes."
    )
    return {
        "case_id": case.get("id"),
        "lesson_text": lesson_text,
        "trigger_conditions": {
            "area": "Yas Island",
            "venue": "Etihad Arena",
            "event_end_after": "22:00",
            "route_delay_minutes_gte": threshold,
        },
        "future_use": "Future Event Readiness Agent should prepare visitor guidance before similar high-risk events.",
    }
