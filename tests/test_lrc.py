"""Unit tests for deduplicated flat Whisper and PyAV-free LRC module."""
from __future__ import annotations

import builtins
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from app.modules import lrc


def test_align_word_lists_handles_cyrillic_and_monotonicity():
    user_lines = [
        ["Белый", "снег", "серый", "лёд"],
        ["На", "растрескавшейся", "земле"],
    ]
    asr_words = [
        ("Белый", 1.0, 1.4),
        ("снег", 1.45, 1.85),
        ("серый", 1.9, 2.3),
        ("лед", 2.35, 2.75),
        ("На", 4.1, 4.3),
        ("растрескавшейся", 4.35, 5.1),
        ("земле", 5.15, 5.7),
    ]
    out = lrc.align_word_lists(user_lines, asr_words, total_duration=8.0)
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 2
    assert "Белый" in lines[0] and "лёд" in lines[0]
    assert "растрескавшейся" in lines[1] and "земле" in lines[1]

    # Check timestamps are monotonically non-decreasing
    import re

    tags = re.findall(r"<(\d{2}:\d{2}\.\d{2})>", out)
    times = [int(t[:2]) * 60 + float(t[3:]) for t in tags]
    assert len(times) >= 7
    assert times == sorted(times)


def test_align_lyrics_accepts_ndarray_and_strips_section_headers(monkeypatch):
    class _FakeModel:
        def transcribe(self, audio, **kwargs):
            assert isinstance(audio, np.ndarray)
            assert audio.dtype == np.float32
            assert kwargs.get("language") == "ru"
            seg = SimpleNamespace(
                start=0.5,
                end=3.2,
                text="Привет мир Поём вместе",
                words=[
                    SimpleNamespace(word="Привет", start=0.5, end=1.0),
                    SimpleNamespace(word="мир", start=1.1, end=1.5),
                    SimpleNamespace(word="Поём", start=2.0, end=2.5),
                    SimpleNamespace(word="вместе", start=2.6, end=3.2),
                ],
            )
            return [seg], None

    monkeypatch.setattr(lrc, "_get_whisper_model", lambda model_size="small": _FakeModel())

    pcm_16k = np.zeros(16000 * 5, dtype=np.float32)
    lyrics = "[Куплет 1]\nПривет мир\n[Припев]\nПоём вместе"
    out = lrc.align_lyrics_with_whisper(pcm_16k, lyrics, language="auto")

    assert "[Куплет 1]" not in out
    assert "[Припев]" not in out
    assert "Привет" in out and "вместе" in out
    assert "<00:" in out


def test_get_whisper_model_dir_prefers_flat_folder(tmp_path: Path, monkeypatch):
    flat_dir = tmp_path / "whisper" / "small"
    flat_dir.mkdir(parents=True)
    (flat_dir / "model.bin").write_bytes(b"fake")
    monkeypatch.setattr(lrc, "MODELS_DIR", tmp_path)

    resolved = lrc.get_whisper_model_dir("small")
    assert resolved == flat_dir


def test_faster_whisper_import_works_without_pyav(monkeypatch):
    # Remove any cached faster_whisper / av modules and block real 'av' import
    for key in [k for k in list(sys.modules) if k == "av" or k.startswith("av.") or k == "faster_whisper" or k.startswith("faster_whisper.")]:
        monkeypatch.delitem(sys.modules, key, raising=False)

    real_import = builtins.__import__

    def _blocking_import(name, globals=None, locals=None, fromlist=(), level=0):
        if (name == "av" or name.startswith("av.")) and name not in sys.modules:
            raise ModuleNotFoundError("No module named 'av'")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", _blocking_import)
    lrc._ensure_av_stub()

    import faster_whisper  # noqa: F401

    assert hasattr(faster_whisper, "WhisperModel")
