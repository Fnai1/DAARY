"""Local karaoke library catalog: search, metadata edit, delete, and system status."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.db import get_conn
from app.modules.lrc import get_whisper_model_dir
from app.modules.mdx_onnx import get_mdx_model_path
from app.modules.media import resolve_storage_path

router = APIRouter(prefix="/api/v1", tags=["Library & System"])


class TrackUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    artist: str | None = Field(default=None, min_length=1, max_length=150)
    genre: str | None = Field(default=None, min_length=1, max_length=64)


@router.get("/tracks")
def list_tracks(
    q: str = Query(default="", max_length=120),
    field: str = Query(default="all", pattern="^(all|title|artist|genre)$"),
    genre: str | None = Query(default=None),
) -> dict[str, Any]:
    """Search and filter local SQLite karaoke library (Unicode/Cyrillic case-insensitive)."""
    clean_q = q.strip()
    clean_genre = (
        genre.strip()
        if genre and genre.strip() and genre.strip() not in ("Все", "All", "__all__")
        else None
    )

    conditions = ["status = 'ready'"]
    params: list[Any] = []

    if clean_genre:
        conditions.append("genre = ?")
        params.append(clean_genre)

    if clean_q:
        if field == "title":
            conditions.append("py_lower(title) LIKE '%' || py_lower(?) || '%'")
            params.append(clean_q)
        elif field == "artist":
            conditions.append("py_lower(artist) LIKE '%' || py_lower(?) || '%'")
            params.append(clean_q)
        elif field == "genre":
            conditions.append("py_lower(genre) LIKE '%' || py_lower(?) || '%'")
            params.append(clean_q)
        else:
            conditions.append(
                "(py_lower(title) LIKE '%' || py_lower(?) || '%' OR py_lower(artist) LIKE '%' || py_lower(?) || '%')"
            )
            params.extend([clean_q, clean_q])

    where_sql = " AND ".join(conditions)
    sql = f"""
        SELECT track_id, title, artist, genre, duration_sec, mode, status,
               audio_path, vocals_path, lrc_path, created_at
        FROM tracks
        WHERE {where_sql}
        ORDER BY created_at DESC, track_id DESC
        LIMIT 500
    """

    with get_conn() as conn:
        items = conn.execute(sql, params).fetchall()
        genre_rows = conn.execute(
            "SELECT DISTINCT genre FROM tracks WHERE status = 'ready' ORDER BY py_lower(genre)"
        ).fetchall()

    genres = [r["genre"] for r in genre_rows]
    for item in items:
        vp = resolve_storage_path(item.get("vocals_path"))
        item["has_vocals"] = bool(vp and vp.exists())

    return {
        "items": items,
        "total": len(items),
        "genres": genres,
    }


@router.patch("/tracks/{track_id}")
def update_track_metadata(track_id: int, body: TrackUpdate) -> dict[str, Any]:
    """Update track title, artist, or genre."""
    updates: list[str] = []
    params: list[Any] = []
    for field_name in ("title", "artist", "genre"):
        val = getattr(body, field_name)
        if val is not None:
            cleaned = val.strip()
            if not cleaned:
                raise HTTPException(status_code=400, detail=f"Поле {field_name} не может быть пустым")
            updates.append(f"{field_name} = ?")
            params.append(cleaned)

    if not updates:
        raise HTTPException(status_code=400, detail="Не указаны поля для обновления")

    params.append(track_id)
    with get_conn() as conn:
        cur = conn.execute(f"UPDATE tracks SET {', '.join(updates)} WHERE track_id = ?", params)
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Композиция не найдена")
        track = conn.execute("SELECT * FROM tracks WHERE track_id = ?", (track_id,)).fetchone()

    return {"track": track}


@router.delete("/tracks/{track_id}")
def delete_track(track_id: int) -> dict[str, Any]:
    """Delete a track from SQLite and remove its instrumental, vocal, and LRC files from disk."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT track_id, audio_path, vocals_path, lrc_path FROM tracks WHERE track_id = ?",
            (track_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Композиция не найдена")
        conn.execute("DELETE FROM tracks WHERE track_id = ?", (track_id,))

    for rel in (row["audio_path"], row["vocals_path"], row["lrc_path"]):
        p = resolve_storage_path(rel)
        if p and p.exists():
            try:
                p.unlink()
            except OSError:
                pass

    return {"ok": True, "deleted_track_id": track_id}


@router.get("/system/status")
def system_status() -> dict[str, Any]:
    with get_conn() as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM tracks WHERE status = 'ready'").fetchone()
        track_count = row["cnt"] if row else 0

    return {
        "status": "ok",
        "storage": "SQLite",
        "track_count": track_count,
        "models_ready": {
            "mdx": get_mdx_model_path().exists(),
            "whisper": get_whisper_model_dir("small") is not None,
        },
    }
