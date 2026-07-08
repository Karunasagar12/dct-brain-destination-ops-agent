from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.actions import router as actions_router
from app.api.brain import router as brain_router
from app.api.cases import router as cases_router
from app.api.playbooks import router as playbooks_router
from app.api.replay import router as replay_router
from app.config import ROOT_DIR
from app.db import init_db

app = FastAPI(title="DCT Brain Destination Operations Agent")
init_db()

app.include_router(cases_router)
app.include_router(playbooks_router)
app.include_router(replay_router)
app.include_router(actions_router)
app.include_router(brain_router)

static_dir = ROOT_DIR / "app" / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index():
    return FileResponse(static_dir / "index.html")
