from __future__ import annotations

import json
from pathlib import Path

from app.config import FIXTURE_DIR


def load_fixture(name: str):
    return json.loads((FIXTURE_DIR / name).read_text())
