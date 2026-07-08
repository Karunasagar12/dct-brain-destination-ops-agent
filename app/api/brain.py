from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.brain.lessons import list_lessons, resolve_case

router = APIRouter()


@router.get("/brain/lessons")
def lessons():
    return list_lessons()


@router.post("/cases/{case_id}/resolve")
def resolve(case_id: int):
    try:
        return resolve_case(case_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
