from __future__ import annotations

from fastapi import APIRouter

from app.workflows.audit import list_audit_events

router = APIRouter()


@router.get("/replay/events")
def replay_events(scenario_id: str | None = None):
    return list_audit_events(scenario_id=scenario_id)


@router.get("/replay/cases/{case_id}")
def replay_case(case_id: int):
    return list_audit_events(case_id=case_id)
