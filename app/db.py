from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.config import DATA_DIR, settings


def database_path() -> Path:
    url = settings.database_url
    if url.startswith("sqlite:///"):
        raw = url.replace("sqlite:///", "", 1)
        path = Path(raw)
        if not path.is_absolute():
            path = Path.cwd() / path
        return path
    return DATA_DIR / "dct_brain.db"


def connect() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS signals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                source_type TEXT NOT NULL,
                trust_level TEXT NOT NULL,
                text TEXT NOT NULL,
                location_hint TEXT,
                timestamp TEXT,
                raw_json TEXT,
                reliability REAL
            );
            CREATE TABLE IF NOT EXISTS evidence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                strength TEXT NOT NULL,
                summary TEXT NOT NULL,
                source TEXT NOT NULL,
                raw_json TEXT
            );
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                severity TEXT NOT NULL,
                confidence REAL NOT NULL,
                status TEXT NOT NULL,
                affected_area TEXT NOT NULL,
                recommended_owner TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER,
                action_type TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action_id INTEGER NOT NULL,
                decision TEXT NOT NULL,
                reviewer_note TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS brain_lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER,
                lesson_text TEXT NOT NULL,
                trigger_conditions_json TEXT NOT NULL,
                future_use TEXT NOT NULL,
                created_at TEXT NOT NULL,
                reused_count INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS playbooks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                source_case_id INTEGER,
                trigger_conditions_json TEXT NOT NULL,
                recommended_actions_json TEXT NOT NULL,
                owner TEXT NOT NULL,
                evidence_required_json TEXT NOT NULL,
                expected_outcome TEXT,
                observed_outcome TEXT,
                effectiveness_score REAL,
                reuse_recommendation TEXT,
                created_at TEXT NOT NULL,
                last_used_at TEXT,
                reuse_count INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                case_id INTEGER,
                scenario_id TEXT,
                event_type TEXT NOT NULL,
                summary TEXT NOT NULL,
                payload_json TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        _ensure_column(conn, "signals", "reliability", "REAL")


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, column_type: str) -> None:
    existing = {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in existing:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")


def reset_demo_data(preserve_lessons: bool = False) -> None:
    with connect() as conn:
        tables = ["signals", "evidence", "cases", "actions", "approvals", "audit_events"]
        if not preserve_lessons:
            tables.extend(["brain_lessons", "playbooks"])
        for table in tables:
            conn.execute(f"DELETE FROM {table}")


def insert(table: str, payload: dict[str, Any]) -> int:
    clean = {}
    for key, value in payload.items():
        if key == "id":
            continue
        if isinstance(value, (dict, list)):
            clean[key] = json.dumps(value)
        else:
            clean[key] = value
    cols = ", ".join(clean.keys())
    placeholders = ", ".join(["?"] * len(clean))
    with connect() as conn:
        cur = conn.execute(f"INSERT INTO {table} ({cols}) VALUES ({placeholders})", tuple(clean.values()))
        return int(cur.lastrowid)


def fetch_all(table: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
    return [row_to_dict(r) for r in rows]


def update(table: str, row_id: int, **fields: Any) -> None:
    assignments = ", ".join([f"{key} = ?" for key in fields])
    with connect() as conn:
        conn.execute(f"UPDATE {table} SET {assignments} WHERE id = ?", (*fields.values(), row_id))


def get(table: str, row_id: int) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    return row_to_dict(row) if row else None


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    for key in ["raw_json", "trigger_conditions_json", "recommended_actions_json", "evidence_required_json", "payload_json"]:
        if key in d and isinstance(d[key], str) and d[key]:
            try:
                d[key] = json.loads(d[key])
            except json.JSONDecodeError:
                pass
    return d
