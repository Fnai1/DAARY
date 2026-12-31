"""Integration tests for DAARY 2.0 role-free SQLite + OGG dual-stem FastAPI backend."""
from __future__ import annotations

import io
import wave
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import config, db
from app.modules import catalog, dsp, media
from app.modules.mdx_onnx import get_mdx_model_path


def _make_test_wav_bytes(duration_sec: float = 2.0, sr: int = 44100) -> bytes:
    t = np.linspace(0, duration_sec, int(sr * duration_sec), endpoint=False, dtype=np.float32)
    vocal = 0.4 * np.sin(2 * np.pi * 880.0 * t)
    left = vocal + 0.3 * np.sin(2 * np.pi * 220.0 * t)
    right = vocal + 0.3 * np.sin(2 * np.pi * 330.0 * t)
    stereo = np.stack([left, right], axis=1)
    pcm16 = np.clip(stereo * 24000, -32767, 32767).astype(np.int16)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    return buf.getvalue()


@pytest.fixture()
def isolated_env(tmp_path: Path, monkeypatch):
    storage_dir = tmp_path / "storage"
    uploads_dir = storage_dir / "uploads"
    media_dir = storage_dir / "media"
    db_path = storage_dir / "daary.db"
    for d in (storage_dir, uploads_dir, media_dir):
        d.mkdir(parents=True, exist_ok=True)

    for mod in (config, db, dsp, catalog, media):
        if hasattr(mod, "STORAGE_DIR"):
            monkeypatch.setattr(mod, "STORAGE_DIR", storage_dir)
        if hasattr(mod, "UPLOADS_DIR"):
            monkeypatch.setattr(mod, "UPLOADS_DIR", uploads_dir)
        if hasattr(mod, "MEDIA_DIR"):
            monkeypatch.setattr(mod, "MEDIA_DIR", media_dir)
        if hasattr(mod, "DB_PATH"):
            monkeypatch.setattr(mod, "DB_PATH", db_path)

    monkeypatch.setattr(db, "_DB_INITIALIZED", False)
    db.init_database(force=True)
    return {"storage": storage_dir, "uploads": uploads_dir, "media": media_dir, "db": db_path}


def test_clean_startup_and_status(isolated_env):
    from app.main import app

    with TestClient(app) as client:
        r = client.get("/api/v1/system/status")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert data["storage"] == "SQLite"
        assert data["track_count"] == 0
        assert "mdx" in data["models_ready"] and "whisper" in data["models_ready"]

        tracks = client.get("/api/v1/tracks")
        assert tracks.status_code == 200
        assert tracks.json()["items"] == []
        assert tracks.json()["total"] == 0

        html = client.get("/")
        assert html.status_code == 200
        assert "DAARY" in html.text
        assert 'lang="en"' in html.text
        assert 'data-lang="en"' in html.text and 'data-lang="ru"' in html.text

        # Verify every data-i18n key in index.html exists in both I18N.en and I18N.ru
        import re

        js_text = (config.FRONTEND_DIR / "app.js").read_text(encoding="utf-8")
        keys = re.findall(r'data-i18n(?:-[a-z]+)?="([^"]+)"', html.text)
        assert len(keys) >= 40
        en_block = js_text.split("  en: {")[1].split("  ru: {")[0]
        ru_block = js_text.split("  ru: {")[1].split("};\n")[0]
        missing_en = [k for k in keys if f"    {k}:" not in en_block]
        missing_ru = [k for k in keys if f"    {k}:" not in ru_block]
        assert not missing_en, f"Missing EN i18n keys: {missing_en}"
        assert not missing_ru, f"Missing RU i18n keys: {missing_ru}"


def test_upload_fast_ogg_dual_stem_streaming_and_cleanup(isolated_env):
    from app.main import app

    wav_bytes = _make_test_wav_bytes(2.0)

    with TestClient(app) as client:
        up = client.post(
            "/api/v1/karaoke/upload",
            data={
                "title": "Ночная Песня",
                "artist": "Тест Группа",
                "genre": "Рок",
                "mode": "fast",
                "lyrics": "Первая строка теста\nВторая строка теста",
            },
            files={"file": ("тест_песня.wav", wav_bytes, "audio/wav")},
        )
        assert up.status_code == 200, up.text
        up_data = up.json()
        track_id = up_data["track_id"]
        assert up_data["status"] == "ready"
        assert "[00:" in up_data["lrc_preview"]

        # Uploaded source file must be automatically deleted
        assert list(isolated_env["uploads"].iterdir()) == []

        # OGG instrumental + vocal guide + LRC must exist in media/
        media_files = [p.name for p in isolated_env["media"].iterdir()]
        assert any(name.startswith("inst_") and name.endswith(".ogg") for name in media_files)
        assert any(name.startswith("vocals_") and name.endswith(".ogg") for name in media_files)
        assert any(name.endswith(".lrc") for name in media_files)

        # Cyrillic case-insensitive search (no auth, no age filter)
        search = client.get("/api/v1/tracks", params={"q": "песня"})
        assert search.status_code == 200
        assert search.json()["total"] == 1
        assert search.json()["items"][0]["track_id"] == track_id

        # Bundle exposes both instrumental and vocals URLs
        bundle = client.get(f"/api/v1/tracks/{track_id}/bundle")
        assert bundle.status_code == 200
        b = bundle.json()
        assert b["audio_url"] == f"/api/v1/tracks/{track_id}/audio"
        assert b["vocals_url"] == f"/api/v1/tracks/{track_id}/vocals"
        assert len(b["lrc_lines"]) == 2

        # HTTP 206 Partial Content Range streaming on BOTH /audio and /vocals
        for endpoint in (b["audio_url"], b["vocals_url"]):
            r_206 = client.get(endpoint, headers={"Range": "bytes=0-1023"})
            assert r_206.status_code == 206
            assert r_206.headers["content-range"].startswith("bytes 0-1023/")
            assert r_206.headers["content-type"].startswith("audio/ogg")
            assert len(r_206.content) == 1024

        # Inline metadata PATCH
        patch_res = client.patch(
            f"/api/v1/tracks/{track_id}",
            json={"title": "Обновлённое название", "genre": "Инди"},
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["track"]["title"] == "Обновлённое название"
        assert patch_res.json()["track"]["genre"] == "Инди"

        # LRC PUT edit
        lrc_res = client.put(
            f"/api/v1/tracks/{track_id}/lrc",
            json={"lrc_text": "[00:01.00] Новая строка"},
        )
        assert lrc_res.status_code == 200
        assert lrc_res.json()["lrc_lines"][0]["text"] == "Новая строка"

        # ZIP download (open to everyone, no guest restriction)
        dl = client.get(f"/api/v1/tracks/{track_id}/download")
        assert dl.status_code == 200
        assert "attachment" in dl.headers["content-disposition"]

        # DELETE removes DB record AND all 3 files on disk
        del_res = client.delete(f"/api/v1/tracks/{track_id}")
        assert del_res.status_code == 200
        assert list(isolated_env["media"].iterdir()) == []
        assert client.get("/api/v1/tracks").json()["total"] == 0


def test_invalid_upload_returns_400_and_leaves_no_temp_files(isolated_env):
    from app.main import app

    with TestClient(app) as client:
        bad_ext = client.post(
            "/api/v1/karaoke/upload",
            data={"title": "Bad", "artist": "Test", "genre": "Поп", "mode": "fast"},
            files={"file": ("broken.txt", b"not audio", "text/plain")},
        )
        assert bad_ext.status_code == 400
        assert list(isolated_env["uploads"].iterdir()) == []

        bad_mp3 = client.post(
            "/api/v1/karaoke/upload",
            data={"title": "Corrupt", "artist": "Test", "genre": "Поп", "mode": "fast"},
            files={"file": ("corrupt.mp3", b"not valid mp3 bytes at all", "audio/mpeg")},
        )
        assert bad_mp3.status_code == 400
        assert list(isolated_env["uploads"].iterdir()) == []
        assert client.get("/api/v1/tracks").json()["total"] == 0


@pytest.mark.skipif(not get_mdx_model_path().exists(), reason="Offline MDX ONNX model not present in CI")
def test_upload_ai_mode_onnx_pipeline(isolated_env, monkeypatch):
    from app.main import app

    # Use real MDX-Net ONNX separation, mock only Whisper ASR to keep test fast & deterministic
    monkeypatch.setattr(
        dsp,
        "align_lyrics_with_whisper",
        lambda audio_16k, lyrics, language=None: "[00:00.50] <00:00.50>Привет <00:01.00>мир <00:01.40>\n",
    )

    wav_bytes = _make_test_wav_bytes(1.5)
    with TestClient(app) as client:
        up = client.post(
            "/api/v1/karaoke/upload",
            data={
                "title": "AI Тест",
                "artist": "DAARY",
                "genre": "Электроника",
                "mode": "ai",
                "lyrics": "Привет мир",
            },
            files={"file": ("ai_test.wav", wav_bytes, "audio/wav")},
        )
        assert up.status_code == 200, up.text
        data = up.json()
        assert data["status"] == "ready"
        assert list(isolated_env["uploads"].iterdir()) == []
        bundle = client.get(f"/api/v1/tracks/{data['track_id']}/bundle").json()
        assert bundle["vocals_url"] is not None
        assert bundle["lrc_lines"][0]["text"] == "Привет мир"
