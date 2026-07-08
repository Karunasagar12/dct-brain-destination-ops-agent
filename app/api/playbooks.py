from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.brain.playbooks import list_playbooks, update_effectiveness
from app.workflows.event_readiness import run_event_readiness

router = APIRouter()


class EffectivenessPayload(BaseModel):
    observed_outcome: str
    effectiveness_score: float
    reuse_recommendation: str


@router.get("/playbooks")
def playbooks():
    return list_playbooks()


@router.post("/event-readiness/run")
def event_readiness():
    return run_event_readiness(persist=True)


@router.post("/playbooks/{playbook_id}/effectiveness")
def effectiveness(playbook_id: int, payload: EffectivenessPayload):
    return update_effectiveness(
        playbook_id,
        observed_outcome=payload.observed_outcome,
        effectiveness_score=payload.effectiveness_score,
        reuse_recommendation=payload.reuse_recommendation,
    )
