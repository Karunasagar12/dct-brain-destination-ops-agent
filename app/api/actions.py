from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.db import fetch_all, get, insert, update
from app.workflows.audit import log_audit_event

router = APIRouter()


class EditPayload(BaseModel):
    body: str


class ReviewPayload(BaseModel):
    reviewer_note: str | None = None


@router.get("/actions")
def list_actions():
    return fetch_all("actions")


@router.post("/actions/{action_id}/approve")
def approve_action(action_id: int, payload: ReviewPayload | None = None):
    action = get("actions", action_id)
    if not action:
        raise HTTPException(status_code=404, detail="action not found")
    update("actions", action_id, status="approved")
    approval = {
        "action_id": action_id,
        "decision": "approved",
        "reviewer_note": payload.reviewer_note if payload else "Approved for demo",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    approval_id = insert("approvals", approval)
    log_audit_event("action_approved", f"Approved action {action_id}.", case_id=action.get("case_id"), payload={"action_id": action_id})
    return {"id": approval_id, **approval, "action_status": "approved"}


@router.post("/actions/{action_id}/reject")
def reject_action(action_id: int, payload: ReviewPayload | None = None):
    action = get("actions", action_id)
    if not action:
        raise HTTPException(status_code=404, detail="action not found")
    update("actions", action_id, status="rejected")
    approval = {
        "action_id": action_id,
        "decision": "rejected",
        "reviewer_note": payload.reviewer_note if payload else "Rejected for demo",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    approval_id = insert("approvals", approval)
    log_audit_event("action_rejected", f"Rejected action {action_id}.", case_id=action.get("case_id"), payload={"action_id": action_id})
    return {"id": approval_id, **approval, "action_status": "rejected"}


@router.post("/actions/{action_id}/edit")
def edit_action(action_id: int, payload: EditPayload):
    action = get("actions", action_id)
    if not action:
        raise HTTPException(status_code=404, detail="action not found")
    update("actions", action_id, body=payload.body, status="edited")
    return {**action, "body": payload.body, "status": "edited"}
