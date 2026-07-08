from __future__ import annotations

from fastapi import APIRouter

from app.db import fetch_all
from fastapi import HTTPException

from app.workflows.destination_ops import run_scenario, run_yas_scenario

router = APIRouter()


@router.post("/demo/run-yas-scenario")
def run_demo():
    return run_yas_scenario(persist=True)


@router.post("/demo/run-scenario/{scenario_id}")
def run_named_demo(scenario_id: str):
    try:
        return run_scenario(scenario_id, persist=True)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/cases")
def list_cases():
    return fetch_all("cases")
