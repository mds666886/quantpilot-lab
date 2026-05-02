from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .config import get_settings


def _db_path() -> Path:
    url = get_settings().database_url
    if url.startswith("sqlite:///"):
        return Path(url.replace("sqlite:///", "", 1)).resolve()
    return Path("quantpilot.db").resolve()


def get_connection() -> sqlite3.Connection:
    path = _db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS research_tasks (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                idea TEXT NOT NULL,
                payload TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS model_logs (
                id TEXT PRIMARY KEY,
                research_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL,
                completion_tokens INTEGER NOT NULL,
                duration_ms INTEGER NOT NULL,
                status TEXT NOT NULL,
                input_summary TEXT NOT NULL,
                output_summary TEXT NOT NULL,
                error TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_research_task(task_id: str, created_at: str, status: str, idea: str, payload: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO research_tasks (id, created_at, status, idea, payload)
            VALUES (?, ?, ?, ?, ?)
            """,
            (task_id, created_at, status, idea, json.dumps(payload, ensure_ascii=False)),
        )
        conn.commit()


def get_research_task(task_id: str) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM research_tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        return None
    payload = json.loads(row["payload"])
    payload["id"] = row["id"]
    payload["created_at"] = row["created_at"]
    payload["status"] = row["status"]
    return payload


def list_research_tasks() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, created_at, status, idea FROM research_tasks ORDER BY created_at DESC LIMIT 20"
        ).fetchall()
    return [dict(row) for row in rows]


def save_model_log(log: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO model_logs (
                id, research_id, agent_name, provider, model, prompt_tokens, completion_tokens,
                duration_ms, status, input_summary, output_summary, error, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                log["id"],
                log["research_id"],
                log["agent_name"],
                log["provider"],
                log["model"],
                log["prompt_tokens"],
                log["completion_tokens"],
                log["duration_ms"],
                log["status"],
                log["input_summary"],
                log["output_summary"],
                log.get("error"),
                log["created_at"],
            ),
        )
        conn.commit()

