"""Tests for pure-ONNX MDX-Net vocal separator (zero PyTorch / audio-separator)."""
from __future__ import annotations

import sys

import numpy as np
import pytest

from app.modules.mdx_onnx import get_mdx_model_path


def test_stft_istft_roundtrip_accuracy():
    from app.modules.mdx_onnx import istft_mdx, stft_mdx

    n = 261120  # exact MDX chunk_size = 1024 * 255
    sr = 44100
    t = np.linspace(0, n / sr, n, endpoint=False, dtype=np.float32)
    # Bandlimited stereo signal well below dim_f cutoff (~22 kHz)
    left = 0.4 * np.sin(2 * np.pi * 440.0 * t) + 0.25 * np.sin(2 * np.pi * 1760.0 * t)
    right = 0.35 * np.sin(2 * np.pi * 554.37 * t) + 0.2 * np.sin(2 * np.pi * 2200.0 * t)
    wave = np.stack([left, right], axis=0).astype(np.float32)  # [2, T]

    spec = stft_mdx(wave)
    assert spec.shape == (1, 4, 3072, 256)
    assert spec.dtype == np.float32

    reconstructed = istft_mdx(spec, target_len=n)
    assert reconstructed.shape == (2, n)
    # Ignore tiny boundary reflect edge effects (< 1024 samples)
    err = float(np.max(np.abs(wave[:, 2048:-2048] - reconstructed[:, 2048:-2048])))
    assert err < 1e-3, f"STFT/iSTFT roundtrip error too high: {err}"


@pytest.mark.skipif(not get_mdx_model_path().exists(), reason="Offline MDX ONNX model not present in CI")
def test_separate_mdx_onnx_real_model_and_no_torch():
    assert "torch" not in sys.modules
    assert "audio_separator" not in sys.modules

    from app.modules.mdx_onnx import separate_mdx_onnx

    assert get_mdx_model_path().exists()

    sr = 44100
    n = int(sr * 2.5)
    t = np.linspace(0, 2.5, n, endpoint=False, dtype=np.float32)
    vocal = 0.4 * np.sin(2 * np.pi * 660.0 * t)
    left = vocal + 0.3 * np.sin(2 * np.pi * 110.0 * t)
    right = vocal + 0.3 * np.sin(2 * np.pi * 165.0 * t)
    stereo = np.stack([left, right], axis=1).astype(np.float32)

    progress_values: list[float] = []
    inst, vocals = separate_mdx_onnx(stereo, sr, on_progress=progress_values.append)

    assert inst.shape == stereo.shape
    assert vocals.shape == stereo.shape
    assert inst.dtype == np.float32
    assert vocals.dtype == np.float32
    assert np.all(np.isfinite(inst)) and np.all(np.isfinite(vocals))
    assert float(np.max(np.abs(inst))) <= 0.995
    assert float(np.max(np.abs(vocals))) <= 0.995
    assert len(progress_values) == 1  # 2.5s clip fits in a single chunk (no redundant trailing chunk)
    assert progress_values == sorted(progress_values)
    assert progress_values[-1] == 1.0
    assert "torch" not in sys.modules
    assert "audio_separator" not in sys.modules


def test_chunk_starts_covers_full_length_without_redundant_tail():
    from app.modules.mdx_onnx import _compute_chunk_starts

    # Short clip fitting in one chunk -> exactly [0]
    assert _compute_chunk_starts(total_len=261120, chunk_size=261120, step=195840) == [0]
    # Longer clip -> every chunk is full chunk_size and final chunk ends exactly at total_len
    starts = _compute_chunk_starts(total_len=600000, chunk_size=261120, step=195840)
    assert starts[0] == 0
    assert starts[-1] + 261120 == 600000
    assert len(starts) == 3
    assert all(b - a <= 195840 for a, b in zip(starts, starts[1:]))
