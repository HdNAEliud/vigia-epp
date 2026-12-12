"""Persistencia de incidencias en SQLite (D6, RF4).

FS de Render es efimero entre reinicios: limitacion documentada. Ruta portable:
tempfile.gettempdir() (Windows %TEMP%, Linux /tmp), sobrescribible con VIGIA_DB.
Una fila por alerta confirmada (flanco de subida del tracker); evidence_jpeg es
el cuadro original codificado.
"""
from __future__ import annotations

import os
import sqlite3
import tempfile
import threading
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

_DB_PATH = Path(os.environ.get(
    "VIGIA_DB", str(Path(tempfile.gettempdir()) / "vigia_incidencias.db")))
_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
_LOCK = threading.Lock()
_SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    session_id TEXT NOT NULL,
    track_id INTEGER NOT NULL,
    frame INTEGER NOT NULL,
    missing TEXT NOT NULL,
    bbox TEXT NOT NULL,
    evidence_jpeg BLOB NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_incidents_ts ON incidents(ts);
CREATE INDEX IF NOT EXISTS idx_incidents_session ON incidents(session_id);
"""


def _connect() -> sqlite3.Connection:
    con = sqlite3.connect(str(_DB_PATH), timeout=30, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def init() -> None:
    with _LOCK, closing(_connect()) as con:
        con.execute("PRAGMA journal_mode=WAL")
        con.executescript(_SCHEMA)
        con.commit()


def insert_incident(session_id: str, track_id: int, frame: int,
                    missing: list[str], bbox: list[float], evidence: bytes) -> int:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _LOCK, closing(_connect()) as con:
        cur = con.execute(
            "INSERT INTO incidents(ts, session_id, track_id, frame, missing, bbox, evidence_jpeg) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (ts, session_id, track_id, frame, "|".join(sorted(missing)),
             ",".join(f"{c:.2f}" for c in bbox), evidence),
        )
        con.commit()
        return cur.lastrowid


def list_incidents(session_id: str | None = None, limit: int = 100) -> list[dict]:
    with closing(_connect()) as con:
        if session_id:
            rows = con.execute(
                "SELECT id, ts, session_id, track_id, frame, missing, bbox "
                "FROM incidents WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit)).fetchall()
        else:
            rows = con.execute(
                "SELECT id, ts, session_id, track_id, frame, missing, bbox "
                "FROM incidents ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [
        {"id": r["id"], "ts": r["ts"], "session_id": r["session_id"],
         "track_id": r["track_id"], "frame": r["frame"],
         "missing": r["missing"].split("|") if r["missing"] else [],
         "bbox": [float(c) for c in r["bbox"].split(",")] if r["bbox"] else []}
        for r in rows
    ]


def get_incident(incident_id: int) -> dict | None:
    with closing(_connect()) as con:
        row = con.execute(
            "SELECT id, ts, session_id, track_id, frame, missing, bbox, evidence_jpeg "
            "FROM incidents WHERE id = ?", (incident_id,)).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"], "ts": row["ts"], "session_id": row["session_id"],
        "track_id": row["track_id"], "frame": row["frame"],
        "missing": row["missing"].split("|") if row["missing"] else [],
        "bbox": [float(c) for c in row["bbox"].split(",")] if row["bbox"] else [],
        "evidence_jpeg": bytes(row["evidence_jpeg"]),
    }


def count_incidents() -> int:
    with closing(_connect()) as con:
        return con.execute("SELECT COUNT(*) FROM incidents").fetchone()[0]