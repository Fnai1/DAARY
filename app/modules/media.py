"""Media management: HTTP 206 Range streaming (instrumental & vocal guide), LRC parsing/editing, ZIP export."""
from __future__ import annotations

import re
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Header, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.config import MEDIA_DIR, STORAGE_DIR
from app.db import get_conn

router = APIRouter(prefix="/api/v1/tracks", tags=["Media & Streaming"])


class LrcUpdateRequest(BaseModel):
    lrc_text: str


def resolve_storage_path(rel_path: str | None) -> Path | None:
    if not rel_path:
        return None
    full = (STORAGE_DIR / rel_path).resolve()
    try:
        full.relative_to(STORAGE_DIR.resolve())
    except ValueError:
        return None
    return full


def _get_track_or_404(track_id: int) -> dict[str, Any]:
    with get_conn() as conn:
        track = conn.execute("SELECT * FROM tracks WHERE track_id = ?", (track_id,)).fetchone()
    if not track:
        raise HTTPException(status_code=404, detail="Композиция не найдена")
    if track["status"] != "ready":
        raise HTTPException(status_code=400, detail=f"Трек ещё не готов (статус: {track['status']})")
    return track


def _media_type_for(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".ogg":
        return "audio/ogg"
    if ext == ".wav":
        return "audio/wav"
    if ext == ".flac":
        return "audio/flac"
    return "audio/mpeg"


def _stream_audio_file(audio_file: Path, range_header: str | None) -> Response:
    if not audio_file.exists():
        raise HTTPException(status_code=404, detail="Аудиофайл не найден на диске")

    file_size = audio_file.stat().st_size
    media_type = _media_type_for(audio_file)

    if range_header and range_header.startswith("bytes="):
        byte_range = range_header.replace("bytes=", "").split(",")[0].strip()
        start_str, end_str = byte_range.split("-", 1)
        start = int(start_str) if start_str else 0
        end = int(end_str) if end_str else min(start + 1024 * 1024 - 1, file_size - 1)
        end = min(end, file_size - 1)
        if start >= file_size or start > end:
            raise HTTPException(status_code=416, detail="Requested Range Not Satisfiable")
        chunk_len = end - start + 1

        def _iter_range():
            with open(audio_file, "rb") as f:
                f.seek(start)
                remaining = chunk_len
                while remaining > 0:
                    data = f.read(min(65536, remaining))
                    if not data:
                        break
                    remaining -= len(data)
                    yield data

        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(chunk_len),
        }
        return StreamingResponse(_iter_range(), status_code=206, media_type=media_type, headers=headers)

    def _iter_full():
        with open(audio_file, "rb") as f:
            while True:
                data = f.read(65536)
                if not data:
                    break
                yield data

    return StreamingResponse(
        _iter_full(),
        status_code=200,
        media_type=media_type,
        headers={"Accept-Ranges": "bytes", "Content-Length": str(file_size)},
    )


_WORD_TAG_RE = re.compile(r"<(\d{2}:\d{2}(?:\.\d+)?)>")


def _parse_ts(tag: str) -> float | None:
    parts = tag.split(":")
    if len(parts) != 2:
        return None
    try:
        return round(int(parts[0]) * 60.0 + float(parts[1]), 3)
    except ValueError:
        return None


def parse_lrc_text(lrc_text: str) -> list[dict[str, Any]]:
    """Parse standard and Enhanced LRC (`[mm:ss.xx] <mm:ss.xx>word ...`) into structured entries."""
    lines: list[dict[str, Any]] = []
    for raw in lrc_text.splitlines():
        raw = raw.strip()
        if not raw.startswith("[") or "]" not in raw:
            continue
        tag, body = raw[1:].split("]", 1)
        time_sec = _parse_ts(tag)
        if time_sec is None:
            continue

        body = body.strip()
        words: list[dict[str, Any]] = []
        matches = list(_WORD_TAG_RE.finditer(body))
        if matches:
            for idx, m in enumerate(matches):
                w_start = _parse_ts(m.group(1))
                next_pos = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
                w_text = body[m.end() : next_pos].strip()
                if w_start is None:
                    continue
                if not w_text:
                    if words:
                        words[-1]["end"] = max(words[-1]["start"] + 0.12, w_start)
                    continue
                if words and words[-1]["end"] is None:
                    words[-1]["end"] = max(words[-1]["start"] + 0.12, w_start)
                words.append({"start": w_start, "end": None, "text": w_text})
            for w in words:
                if w["end"] is None:
                    w["end"] = round(w["start"] + 0.45, 3)
            plain_text = " ".join(w["text"] for w in words)
        else:
            plain_text = body

        lines.append({"time": time_sec, "tag": tag, "text": plain_text, "words": words})

    lines.sort(key=lambda x: x["time"])
    for i, ln in enumerate(lines):
        next_t = lines[i + 1]["time"] if i + 1 < len(lines) else ln["time"] + 4.0
        ln["end"] = ln["words"][-1]["end"] if ln["words"] else round(min(next_t, ln["time"] + 6.0), 3)
    return lines


@router.get("/{track_id}/bundle")
def get_track_bundle(track_id: int) -> dict[str, Any]:
    """Return track metadata, instrumental/vocal streaming URLs, and parsed LRC lines."""
    track = _get_track_or_404(track_id)
    lrc_text = ""
    lrc_file = resolve_storage_path(track.get("lrc_path"))
    if lrc_file and lrc_file.exists():
        lrc_text = lrc_file.read_text(encoding="utf-8")

    vocals_file = resolve_storage_path(track.get("vocals_path"))
    vocals_url = f"/api/v1/tracks/{track_id}/vocals" if (vocals_file and vocals_file.exists()) else None

    return {
        "track": track,
        "audio_url": f"/api/v1/tracks/{track_id}/audio",
        "vocals_url": vocals_url,
        "download_url": f"/api/v1/tracks/{track_id}/download",
        "lrc_raw": lrc_text,
        "lrc_lines": parse_lrc_text(lrc_text),
    }


@router.get("/{track_id}/audio")
def stream_track_audio(
    track_id: int,
    range_header: str | None = Header(default=None, alias="Range"),
) -> Response:
    """Stream instrumental track with HTTP 206 Partial Content Range support."""
    track = _get_track_or_404(track_id)
    audio_file = resolve_storage_path(track["audio_path"])
    if not audio_file:
        raise HTTPException(status_code=404, detail="Аудиофайл не найден на диске")
    return _stream_audio_file(audio_file, range_header)


@router.get("/{track_id}/vocals")
def stream_track_vocals(
    track_id: int,
    range_header: str | None = Header(default=None, alias="Range"),
) -> Response:
    """Stream isolated vocal guide stem with HTTP 206 Partial Content Range support."""
    track = _get_track_or_404(track_id)
    vocals_file = resolve_storage_path(track.get("vocals_path"))
    if not vocals_file or not vocals_file.exists():
        raise HTTPException(status_code=404, detail="Вокальная дорожка для этого трека отсутствует")
    return _stream_audio_file(vocals_file, range_header)


@router.get("/{track_id}/download")
def download_track(track_id: int) -> Response:
    """Download karaoke bundle (instrumental + .LRC) as a ZIP archive."""
    track = _get_track_or_404(track_id)
    audio_file = resolve_storage_path(track["audio_path"])
    lrc_file = resolve_storage_path(track.get("lrc_path"))
    if not audio_file or not audio_file.exists():
        raise HTTPException(status_code=404, detail="Аудиофайл не найден")

    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(audio_file, arcname=audio_file.name)
        if lrc_file and lrc_file.exists():
            zf.write(lrc_file, arcname=lrc_file.name)
    buf.seek(0)

    safe_name = f"daary_track_{track_id}.zip"
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
    )


@router.put("/{track_id}/lrc")
def update_track_lrc(track_id: int, body: LrcUpdateRequest) -> dict[str, Any]:
    """Update LRC lyrics & timestamps directly."""
    track = _get_track_or_404(track_id)
    lrc_rel = track.get("lrc_path")
    if not lrc_rel:
        lrc_rel = f"media/lyrics_{track_id}.lrc"
        with get_conn() as conn:
            conn.execute("UPDATE tracks SET lrc_path = ? WHERE track_id = ?", (lrc_rel, track_id))

    lrc_file = resolve_storage_path(lrc_rel)
    if not lrc_file:
        lrc_file = MEDIA_DIR / f"lyrics_{track_id}.lrc"
    lrc_file.parent.mkdir(parents=True, exist_ok=True)
    clean_text = body.lrc_text.strip() + "\n"
    lrc_file.write_text(clean_text, encoding="utf-8")

    return {"ok": True, "lrc_raw": clean_text, "lrc_lines": parse_lrc_text(clean_text)}
