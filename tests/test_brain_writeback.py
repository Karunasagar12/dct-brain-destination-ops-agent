from app.brain.memory import build_lesson_from_case


def test_resolved_yas_case_creates_reusable_lesson():
    case = {
        "id": 1,
        "title": "Post-event transport friction at Yas Island",
        "affected_area": "Yas Island / Etihad Arena outbound routes",
    }
    route = {"delay_minutes": 28, "risk": "high"}
    lesson = build_lesson_from_case(case, route)
    assert "Yas Island" in lesson["lesson_text"]
    assert lesson["trigger_conditions"]["route_delay_minutes_gte"] == 20
    assert "future" in lesson["future_use"].lower()
