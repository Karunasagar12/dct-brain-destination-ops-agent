from __future__ import annotations

from fastapi import APIRouter

from app.db import fetch_all
from app.workflows.destination_ops import run_yas_scenario

router = APIRouter()


@router.post("/demo/run-yas-scenario")
def run_demo():
    return run_yas_scenario(persist=True)


@router.get("/cases")
def list_cases():
    return fetch_all("cases")
