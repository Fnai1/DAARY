"""Audio DSP & AI Vocal Separation pipeline (pure-ONNX MDX-Net + CPU Mid-Side + OGG Vorbis + Whisper LRC)."""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile

from app.config import MEDIA_DIR, UPLOADS_DIR
from app.db import get_conn
from app.modules.lrc import align_lyrics_with_whisper, generate_lrc_from_pcm, transcribe_vocals_to_lrc
from app.modules.mdx_onnx import separate_mdx_onnx

router = APIRouter(prefix="/api/v1/karaoke", tags=["Audio DSP, AI & LRC"])

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".flac", ".ogg"}
MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # 50 MB


def _decode_audio_to_float32(file_path: Path) -> tuple[np.ndarray, int]:
    """Decode WAV/MP3/FLAC/OGG via memory bytes (supports Cyrillic/Unicode paths on Windows)."""
    import miniaudio

    raw_bytes = file_path.read_bytes()
    decoded = miniaudio.decode(
        raw_bytes,
        output_format=miniaudio.SampleFormat.FLOAT32,
        nchannels=2,
        sample_rate=44100,
    )
    samples = np.frombuffer(decoded.samples, dtype=np.float32)
    stereo = samples.reshape(-1, 2).copy()
    return stereo, decoded.sample_rate


def suppress_vocal_midside_fft(stereo_pcm: np.ndarray, sample_rate: int) -> np.ndarray:
    """Fast CPU fallback: suppress centered vocal frequencies (300-3400 Hz) via Mid-Side + Butterworth."""
    from scipy.signal import butter, sosfiltfilt

    left = stereo_pcm[:, 0].astype(np.float64)
    right = stereo_pcm[:, 1].astype(np.float64)

    mid = 0.5 * (left + right)
    side = 0.5 * (left - right)

    nyquist = 0.5 * sample_rate
    low = max(20.0 / nyquist, 300.0 / nyquist)
    high = min(0.98, 3400.0 / nyquist)

    if len(mid) > 64 and low < high:
        sos_band = butter(4, [low, high], btype="bandpass", output="sos")
        vocal_band = sosfiltfilt(sos_band, mid)
        mid_clean = mid - 0.92 * vocal_band
    else:
        mid_clean = mid

    out_l = mid_clean + side
    out_r = mid_clean - side
    out = np.stack([out_l, out_r], axis=1)

    peak = float(np.max(np.abs(out))) if out.size else 1.0
    if peak > 0.98:
        out = out * (0.95 / peak)
    return out.astype(np.float32)


def _save_stereo_ogg(path: Path, stereo_float32: np.ndarray, sample_rate: int) -> None:
    """Write compressed OGG Vorbis stereo audio (supports Cyrillic/Unicode paths via file handle)."""
    import soundfile as sf

    clipped = np.clip(stereo_float32, -0.99, 0.99).astype(np.float32)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        sf.write(f, clipped, sample_rate, format="OGG", subtype="VORBIS")


def _resample_mono_16k(stereo_float32: np.ndarray, sample_rate: int) -> np.ndarray:
    """Convert stereo float32 PCM to 16 kHz mono float32 in memory for Whisper."""
    from math import gcd
    from scipy.signal import resample_poly

    mono = (0.5 * (stereo_float32[:, 0] + stereo_float32[:, 1])).astype(np.float32)
    if sample_rate == 16000:
        return np.ascontiguousarray(mono, dtype=np.float32)
    g = gcd(16000, sample_rate)
    up = 16000 // g
    down = sample_rate // g
    resampled = resample_poly(mono, up, down)
    return np.ascontiguousarray(resampled, dtype=np.float32)


def _update_job(job_id: int, stage: str, progress: int, error_msg: str | None = None) -> None:
    with get_conn() as conn:
        if stage in ("done", "failed"):
            conn.execute(
                """
                UPDATE dsp_jobs
                SET stage = ?, progress = ?, error_msg = ?, finished_at = datetime('now')
                WHERE job_id = ?
                """,
                (stage, progress, error_msg, job_id),
            )
        else:
            conn.execute(
                "UPDATE dsp_jobs SET stage = ?, progress = ? WHERE job_id = ?",
                (stage, progress, job_id),
            )


def _process_track_pipeline(
    track_id: int,
    job_id: int,
    upload_path: Path,
    out_inst_path: Path,
    out_vocals_path: Path,
    out_lrc_path: Path,
    lyrics: str,
    mode: str,
    language: str,
) -> tuple[int, str]:
    """Execute full vocal separation + OGG dual-stem export + LRC generation, always cleaning upload_path."""
    try:
        # Stage 1: Decode audio to 44.1 kHz stereo float32
        _update_job(job_id, "parse", 15)
        stereo_pcm, sr = _decode_audio_to_float32(upload_path)
        duration_sec = max(1, int(round(len(stereo_pcm) / float(sr))))

        # Stage 2: Vocal separation (pure ONNX MDX-Net or fast CPU Mid-Side)
        _update_job(job_id, "separate", 22)
        if mode == "ai":
            last_pct = 22

            def _on_sep_progress(frac: float) -> None:
                nonlocal last_pct
                pct = min(72, 22 + int(frac * 50))
                if pct >= last_pct + 4 or pct == 72:
                    last_pct = pct
                    _update_job(job_id, "separate", pct)

            instrumental, vocals = separate_mdx_onnx(stereo_pcm, sr, on_progress=_on_sep_progress)
        else:
            instrumental = suppress_vocal_midside_fft(stereo_pcm, sr)
            vocals = np.clip(stereo_pcm - instrumental, -0.99, 0.99).astype(np.float32)
            _update_job(job_id, "separate", 70)

        # Save compressed OGG stems (instrumental + vocal guide)
        _save_stereo_ogg(out_inst_path, instrumental, sr)
        _save_stereo_ogg(out_vocals_path, vocals, sr)

        # Stage 3: LRC generation (Whisper ASR or Forced Alignment directly on in-memory 16k vocals)
        _update_job(job_id, "lrc_gen", 80)
        clean_lyrics = (lyrics or "").strip()
        if mode == "ai":
            vocals_16k = _resample_mono_16k(vocals, sr)
            if clean_lyrics:
                lrc_content = align_lyrics_with_whisper(vocals_16k, clean_lyrics, language=language)
            else:
                lrc_content = transcribe_vocals_to_lrc(vocals_16k, language=language)
        else:
            mono_orig = 0.5 * (stereo_pcm[:, 0] + stereo_pcm[:, 1])
            lrc_content = generate_lrc_from_pcm(mono_orig, sr, clean_lyrics)

        out_lrc_path.parent.mkdir(parents=True, exist_ok=True)
        out_lrc_path.write_text(lrc_content, encoding="utf-8")

        # Stage 4: Mark ready
        with get_conn() as conn:
            conn.execute(
                "UPDATE dsp_jobs SET stage = 'done', progress = 100, finished_at = datetime('now') WHERE job_id = ?",
                (job_id,),
            )
            conn.execute(
                "UPDATE tracks SET duration_sec = ?, status = 'ready' WHERE track_id = ?",
                (duration_sec, track_id),
            )
        return duration_sec, lrc_content
    except Exception as exc:
        _update_job(job_id, "failed", 0, str(exc))
        with get_conn() as conn:
            conn.execute("UPDATE tracks SET status = 'error' WHERE track_id = ?", (track_id,))
        for partial in (out_inst_path, out_vocals_path, out_lrc_path):
            if partial.exists():
                try:
                    partial.unlink()
                except OSError:
                    pass
        raise
    finally:
        if upload_path.exists():
            try:
                upload_path.unlink()
            except OSError:
                pass


@router.post("/upload")
async def upload_and_process_karaoke(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(..., min_length=1, max_length=200),
    artist: str = Form(..., min_length=1, max_length=150),
    genre: str = Form(default="Другое", max_length=64),
    lyrics: str = Form(default=""),
    mode: str = Form(default="ai"),
    language: str = Form(default="auto"),
    async_job: bool = Form(default=False),
) -> dict[str, Any]:
    """Upload WAV/MP3/FLAC/OGG and generate OGG instrumental + vocal guide + .LRC."""
    if mode not in ("ai", "fast"):
        raise HTTPException(status_code=400, detail="Недопустимый режим обработки (ai или fast)")

    orig_name = file.filename or "track.wav"
    ext = Path(orig_name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Неподдерживаемый формат файла '{ext}'. Допустимы: WAV, MP3, FLAC, OGG",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Загруженный файл пуст")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Размер файла превышает лимит 50 МБ")

    uid = uuid.uuid4().hex[:12]
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    upload_path = UPLOADS_DIR / f"upload_{uid}{ext}"
    upload_path.write_bytes(raw_bytes)

    out_inst_name = f"inst_{uid}.ogg"
    out_vocals_name = f"vocals_{uid}.ogg"
    out_lrc_name = f"lyrics_{uid}.lrc"
    out_inst_path = MEDIA_DIR / out_inst_name
    out_vocals_path = MEDIA_DIR / out_vocals_name
    out_lrc_path = MEDIA_DIR / out_lrc_name

    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO tracks (title, artist, genre, duration_sec, audio_path, vocals_path, lrc_path, mode, status)
            VALUES (?, ?, ?, 0, ?, ?, ?, ?, 'processing')
            """,
            (
                title.strip(),
                artist.strip(),
                genre.strip() or "Другое",
                f"media/{out_inst_name}",
                f"media/{out_vocals_name}",
                f"media/{out_lrc_name}",
                mode,
            ),
        )
        track_id = int(cur.lastrowid)
        jcur = conn.execute(
            "INSERT INTO dsp_jobs (track_id, stage, progress) VALUES (?, 'queued', 10)",
            (track_id,),
        )
        job_id = int(jcur.lastrowid)

    if async_job:
        background_tasks.add_task(
            _process_track_pipeline,
            track_id,
            job_id,
            upload_path,
            out_inst_path,
            out_vocals_path,
            out_lrc_path,
            lyrics,
            mode,
            language,
        )
        return {
            "track_id": track_id,
            "job_id": job_id,
            "status": "processing",
            "mode": mode,
        }

    try:
        duration_sec, lrc_content = _process_track_pipeline(
            track_id,
            job_id,
            upload_path,
            out_inst_path,
            out_vocals_path,
            out_lrc_path,
            lyrics,
            mode,
            language,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Ошибка декодирования или AI/ЦОС обработки: {exc}")

    return {
        "track_id": track_id,
        "job_id": job_id,
        "status": "ready",
        "duration_sec": duration_sec,
        "audio_url": f"/api/v1/tracks/{track_id}/audio",
        "vocals_url": f"/api/v1/tracks/{track_id}/vocals",
        "lrc_preview": lrc_content,
    }


@router.get("/jobs/{job_id}")
def get_dsp_job_status(job_id: int) -> dict[str, Any]:
    with get_conn() as conn:
        job = conn.execute("SELECT * FROM dsp_jobs WHERE job_id = ?", (job_id,)).fetchone()
    if not job:
        raise HTTPException(status_code=404, detail="Задача обработки не найдена")
    return {"job": job}
