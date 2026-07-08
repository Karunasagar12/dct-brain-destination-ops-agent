from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class Signal:
    source: str
    source_type: str
    trust_level: str
    text: str
    location_hint: str = ""
    timestamp: str = ""
    raw_json: dict[str, Any] | None = None
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["raw_json"] = self.raw_json or {}
        return d


@dataclass
class Evidence:
    type: str
    strength: str
    summary: str
    source: str
    raw_json: dict[str, Any] | None = None
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["raw_json"] = self.raw_json or {}
        return d


@dataclass
class Case:
    title: str
    severity: str
    confidence: float
    status: str
    affected_area: str
    recommended_owner: str
    created_at: str = ""
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DraftedAction:
    case_id: int | None
    action_type: str
    title: str
    body: str
    status: str = "drafted"
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BrainLesson:
    case_id: int | None
    lesson_text: str
    trigger_conditions_json: dict[str, Any]
    future_use: str
    created_at: str = ""
    reused_count: int = 0
    id: int | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
