from __future__ import annotations

from app.adapters.llm import draft_with_template


def draft_actions(case: dict, evidence: list[dict]) -> list[dict]:
    if case.get("confidence", 0) < 0.70:
        return []
    specs = [
        ("partner_alert", "Hotel and partner transport advisory"),
        ("faq_update", "Concierge FAQ update for Yas Island event exits"),
        ("executive_brief", "Executive evidence brief: Yas Island visitor friction"),
    ]
    return [
        {
            "case_id": case.get("id"),
            "action_type": action_type,
            "title": title,
            "body": draft_with_template(action_type, case, evidence),
            "status": "drafted",
        }
        for action_type, title in specs
    ]
