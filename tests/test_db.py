"""Unit tests for DAARY 2.0 local SQLite storage layer."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from app import config, db


def _patch_paths(monkeypatch, tmp_path: Path) -> tuple[Path, Path]:
    db_path = tmp_path / "daary.db"
    uploads_dir = tmp_path / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(config, "DB_PATH", db_path)
    monkeypatch.setattr(config, "UPLOADS_DIR", uploads_dir)
    monkeypatch.setattr(db, "DB_PATH", db_path)
    monkeypatch.setattr(db, "UPLOADS_DIR", uploads_dir)
    return db_path, uploads_dir


def test_init_database_empty_and_idempotent(tmp_path: Path, monkeypatch):
    db_path, _ = _patch_paths(monkeypatch, tmp_path)

    db.init_database(force=True)
    assert db_path.exists()

    with db.get_conn() as conn:
        journal = conn.execute("PRAGMA journal_mode").fetchone()["journal_mode"]
        fk = conn.execute("PRAGMA foreign_keys").fetchone()["foreign_keys"]
        count = conn.execute("SELECT COUNT(*) AS cnt FROM tracks").fetchone()["cnt"]

    assert journal.lower() == "wal"
    assert fk == 1
    assert count == 0

    # Calling init_database again must remain idempotent and keep 0 starter tracks
    db.init_database(force=True)
    with db.get_conn() as conn:
        count2 = conn.execute("SELECT COUNT(*) AS cnt FROM tracks").fetchone()["cnt"]
    assert count2 == 0


def test_cyrillic_case_insensitive_search(tmp_path: Path, monkeypatch):
    _patch_paths(monkeypatch, tmp_path)
    db.init_database(force=True)

    with db.get_conn() as conn:
        conn.execute(
            """
            INSERT INTO tracks (title, artist, genre, duration_sec, audio_path, vocals_path, lrc_path, mode, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'ai', 'ready')
            """,
            ("Звезда По Имени Солнце", "Кино", "Рок", 225, "media/inst_1.ogg", "media/vocals_1.ogg", "media/lyrics_1.lrc"),
        )

    with db.get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM tracks WHERE py_lower(title) LIKE '%' || py_lower(?) || '%'",
            ("звезда",),
        ).fetchall()
        rows_artist = conn.execute(
            "SELECT * FROM tracks WHERE py_lower(artist) LIKE '%' || py_lower(?) || '%'",
            ("КИНО",),
        ).fetchall()

    assert len(rows) == 1
    assert rows[0]["title"] == "Звезда По Имени Солнце"
    assert len(rows_artist) == 1


def test_startup_recovery_marks_stuck_processing_and_sweeps_uploads(tmp_path: Path, monkeypatch):
    _, uploads_dir = _patch_paths(monkeypatch, tmp_path)
    db.init_database(force=True)

    stale_upload = uploads_dir / "upload_stale123.mp3"
    stale_upload.write_bytes(b"stale temp data")
    media_dir = tmp_path / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(config, "STORAGE_DIR", tmp_path)
    monkeypatch.setattr(db, "STORAGE_DIR", tmp_path)
    orphan_inst = media_dir / "inst_x.ogg"
    orphan_vocals = media_dir / "vocals_x.ogg"
    orphan_inst.write_bytes(b"orphan ogg")
    orphan_vocals.write_bytes(b"orphan vocals")

    with db.get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO tracks (title, artist, genre, duration_sec, audio_path, vocals_path, mode, status)
            VALUES ('Stuck', 'Tester', 'Поп', 0, 'media/inst_x.ogg', 'media/vocals_x.ogg', 'ai', 'processing')
            """
        )
        track_id = cur.lastrowid
        conn.execute(
            "INSERT INTO dsp_jobs (track_id, stage, progress) VALUES (?, 'separate', 45)",
            (track_id,),
        )

    db.init_database(force=True)

    with db.get_conn() as conn:
        tr = conn.execute("SELECT status FROM tracks WHERE track_id = ?", (track_id,)).fetchone()
        job = conn.execute("SELECT stage, error_msg, finished_at FROM dsp_jobs WHERE track_id = ?", (track_id,)).fetchone()

    assert tr["status"] == "error"
    assert job["stage"] == "failed"
    assert job["error_msg"]
    assert job["finished_at"] is not None
    assert not stale_upload.exists()
    assert not orphan_inst.exists()
    assert not orphan_vocals.exists()
