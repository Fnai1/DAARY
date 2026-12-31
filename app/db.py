"""Local SQLite storage layer for DAARY 2.0 (zero external DB server, zero seeding)."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from app.config import DB_PATH, STORAGE_DIR, UPLOADS_DIR

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tracks (
    track_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title          TEXT NOT NULL,
    artist         TEXT NOT NULL,
    genre          TEXT NOT NULL DEFAULT 'Другое',
    duration_sec   INTEGER NOT NULL DEFAULT 0 CHECK (duration_sec >= 0),
    audio_path     TEXT NOT NULL,
    vocals_path    TEXT,
    lrc_path       TEXT,
    mode           TEXT NOT NULL DEFAULT 'ai' CHECK (mode IN ('ai', 'fast')),
    status         TEXT NOT NULL DEFAULT 'processing' CHECK (status IN ('processing', 'ready', 'error')),
    created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS dsp_jobs (
    job_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    track_id       INTEGER NOT NULL REFERENCES tracks(track_id) ON DELETE CASCADE,
    stage          TEXT NOT NULL DEFAULT 'queued'
                   CHECK (stage IN ('queued', 'parse', 'separate', 'lrc_gen', 'done', 'failed')),
    progress       INTEGER NOT NULL DEFAULT 0 CHECK (progress BETWEEN 0 AND 100),
    error_msg      TEXT,
    started_at     TEXT NOT NULL DEFAULT (datetime('now')),
    finished_at    TEXT
);

CREATE INDEX IF NOT EXISTS idx_tracks_created ON tracks (created_at DESC, track_id DESC);
CREATE INDEX IF NOT EXISTS idx_tracks_genre_status ON tracks (status, genre);
CREATE INDEX IF NOT EXISTS idx_dsp_jobs_track ON dsp_jobs (track_id, started_at DESC);
"""


def _dict_factory(cursor: sqlite3.Cursor, row: tuple[Any, ...]) -> dict[str, Any]:
    return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}


def _py_lower(value: str | None) -> str:
    return value.lower() if isinstance(value, str) else ""


@contextmanager
def get_conn(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    target = Path(db_path) if db_path is not None else DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=30.0, check_same_thread=False)
    conn.row_factory = _dict_factory
    conn.create_function("py_lower", 1, _py_lower)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _sweep_uploads(uploads_dir: Path) -> None:
    if not uploads_dir.exists():
        return
    for item in uploads_dir.iterdir():
        if item.is_file():
            try:
                item.unlink()
            except OSError:
                pass


_DB_INITIALIZED = False


def init_database(force: bool = False, db_path: Path | None = None) -> None:
    """Create SQLite schema, recover any orphaned processing jobs, and sweep temp uploads."""
    global _DB_INITIALIZED
    if _DB_INITIALIZED and not force and db_path is None:
        return

    orphan_paths: list[str] = []
    with get_conn(db_path) as conn:
        conn.executescript(_SCHEMA_SQL)
        stuck_rows = conn.execute(
            "SELECT audio_path, vocals_path, lrc_path FROM tracks WHERE status = 'processing'"
        ).fetchall()
        for r in stuck_rows:
            for col in ("audio_path", "vocals_path", "lrc_path"):
                if r.get(col):
                    orphan_paths.append(r[col])
        conn.execute(
            """
            UPDATE tracks
            SET status = 'error'
            WHERE status = 'processing'
            """
        )
        conn.execute(
            """
            UPDATE dsp_jobs
            SET stage = 'failed',
                error_msg = COALESCE(error_msg, 'Обработка была прервана при прошлом закрытии программы'),
                finished_at = COALESCE(finished_at, datetime('now'))
            WHERE stage NOT IN ('done', 'failed')
            """
        )

    storage_root = STORAGE_DIR.resolve()
    for rel in orphan_paths:
        p = (STORAGE_DIR / rel).resolve()
        try:
            p.relative_to(storage_root)
        except ValueError:
            continue
        if p.exists() and p.is_file():
            try:
                p.unlink()
            except OSError:
                pass

    _sweep_uploads(UPLOADS_DIR)
    if db_path is None:
        _DB_INITIALIZED = True
