"""Pure ONNX Runtime + NumPy MDX-Net vocal separator (UVR-MDX-NET-Inst_HQ_3.onnx).

Replaces audio-separator/PyTorch/librosa/llvmlite with identical STFT/iSTFT and
chunked overlap-add inference directly over onnxruntime (~520 MB smaller bundle).
"""
from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from app.config import MODELS_DIR

AI_VOCAL_MODEL = "UVR-MDX-NET-Inst_HQ_3.onnx"

# Verified UVR model parameters for UVR-MDX-NET-Inst_HQ_3.onnx
MDX_N_FFT = 6144
MDX_HOP_LENGTH = 1024
MDX_DIM_F = 3072
MDX_DIM_T = 256
MDX_COMPENSATE = 1.022

_session_lock = threading.Lock()
_cached_session = None
_cached_model_path: Path | None = None
_window_cache: dict[int, np.ndarray] = {}


def get_mdx_model_path() -> Path:
    return MODELS_DIR / "separator" / AI_VOCAL_MODEL


def _periodic_hann(n_fft: int) -> np.ndarray:
    win = _window_cache.get(n_fft)
    if win is None:
        win = np.hanning(n_fft + 1)[:-1].astype(np.float32)
        _window_cache[n_fft] = win
    return win


def stft_mdx(
    wave_stereo: np.ndarray,
    n_fft: int = MDX_N_FFT,
    hop_length: int = MDX_HOP_LENGTH,
    dim_f: int = MDX_DIM_F,
) -> np.ndarray:
    """Compute centered periodic-Hann STFT matching torch.stft for MDX-Net ONNX input.

    Args:
        wave_stereo: float32 array of shape [2, T].
    Returns:
        float32 array of shape [1, 4, dim_f, frames] (L_re, L_im, R_re, R_im).
    """
    arr = np.asarray(wave_stereo, dtype=np.float32)
    if arr.ndim != 2 or arr.shape[0] != 2:
        raise ValueError(f"Expected stereo array [2, T], got {arr.shape}")

    pad = n_fft // 2
    padded = np.pad(arr, ((0, 0), (pad, pad)), mode="reflect")
    frames = sliding_window_view(padded, n_fft, axis=-1)[:, ::hop_length, :]  # [2, F, n_fft]
    win = _periodic_hann(n_fft)
    windowed = frames * win[None, None, :]
    complex_spec = np.fft.rfft(windowed, n=n_fft, axis=-1)  # [2, F, n_bins]
    # Transpose to [2, n_bins, F] and trim frequency bins to dim_f
    spec = np.transpose(complex_spec, (0, 2, 1))[:, :dim_f, :]

    out = np.empty((1, 4, dim_f, spec.shape[-1]), dtype=np.float32)
    out[0, 0] = spec[0].real
    out[0, 1] = spec[0].imag
    out[0, 2] = spec[1].real
    out[0, 3] = spec[1].imag
    return out


def istft_mdx(
    spec: np.ndarray,
    n_fft: int = MDX_N_FFT,
    hop_length: int = MDX_HOP_LENGTH,
    target_len: int | None = None,
) -> np.ndarray:
    """Inverse STFT matching torch.istft(..., center=True) in pure NumPy.

    Args:
        spec: float32 array of shape [1, 4, dim_f, frames].
    Returns:
        float32 array of shape [2, T].
    """
    arr = np.asarray(spec, dtype=np.float32)
    if arr.ndim != 4 or arr.shape[0] != 1 or arr.shape[1] != 4:
        raise ValueError(f"Expected spec [1, 4, dim_f, frames], got {arr.shape}")

    _, _, dim_f, n_frames = arr.shape
    n_bins = n_fft // 2 + 1
    if dim_f < n_bins:
        padded_spec = np.pad(arr[0], ((0, 0), (0, n_bins - dim_f), (0, 0)), mode="constant")
    else:
        padded_spec = arr[0, :, :n_bins, :]

    complex_l = padded_spec[0] + 1j * padded_spec[1]
    complex_r = padded_spec[2] + 1j * padded_spec[3]
    complex_lr = np.stack([complex_l, complex_r], axis=0)  # [2, n_bins, n_frames]
    time_frames = np.fft.irfft(np.transpose(complex_lr, (0, 2, 1)), n=n_fft, axis=-1).astype(np.float32)

    win = _periodic_hann(n_fft)
    win_sq = win * win
    out_len = n_fft + (n_frames - 1) * hop_length
    out = np.zeros((2, out_len), dtype=np.float32)
    win_env = np.zeros(out_len, dtype=np.float32)

    for idx in range(n_frames):
        pos = idx * hop_length
        out[:, pos : pos + n_fft] += time_frames[:, idx, :] * win[None, :]
        win_env[pos : pos + n_fft] += win_sq

    pad = n_fft // 2
    out /= np.maximum(win_env[None, :], 1e-8)
    trimmed = out[:, pad : out_len - pad]
    if target_len is not None:
        trimmed = trimmed[:, :target_len]
    return trimmed


def _get_session(model_path: Path):
    global _cached_session, _cached_model_path
    with _session_lock:
        if _cached_session is not None and _cached_model_path == model_path:
            return _cached_session

        if not model_path.exists():
            raise FileNotFoundError(f"AI-модель разделения вокала не найдена: {model_path}")

        import onnxruntime as ort

        opts = ort.SessionOptions()
        opts.log_severity_level = 3
        available = ort.get_available_providers()
        providers = [p for p in ("CUDAExecutionProvider", "DmlExecutionProvider", "CPUExecutionProvider") if p in available]
        if not providers:
            providers = ["CPUExecutionProvider"]

        _cached_session = ort.InferenceSession(str(model_path), sess_options=opts, providers=providers)
        _cached_model_path = model_path
        return _cached_session


def _compute_chunk_starts(total_len: int, chunk_size: int, step: int) -> list[int]:
    """Compute chunk start offsets covering [0, total_len) with full chunk_size windows and no redundant tail."""
    if total_len <= chunk_size:
        return [0]
    starts: list[int] = []
    pos = 0
    last_valid = total_len - chunk_size
    while pos < last_valid:
        starts.append(pos)
        pos += step
    starts.append(last_valid)
    return starts


def separate_mdx_onnx(
    stereo_pcm: np.ndarray,
    sample_rate: int = 44100,
    overlap: float = 0.25,
    on_progress: Callable[[float], None] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Separate stereo PCM [N, 2] into (instrumental [N, 2], vocals [N, 2]) via ONNX MDX-Net."""
    del sample_rate  # UVR-MDX-NET-Inst_HQ_3 operates at 44.1 kHz
    audio = np.asarray(stereo_pcm, dtype=np.float32)
    if audio.ndim != 2 or audio.shape[1] != 2:
        raise ValueError(f"Expected stereo PCM [N, 2], got {audio.shape}")

    n_samples = audio.shape[0]
    if n_samples == 0:
        empty = np.zeros((0, 2), dtype=np.float32)
        return empty, empty

    session = _get_session(get_mdx_model_path())
    input_name = session.get_inputs()[0].name

    # Transpose to [2, N] and normalize peak before demixing (matches MDXSeparator)
    mix = audio.T.copy()
    peak = float(np.max(np.abs(mix)))
    if peak < 1e-7:
        zeros = np.zeros_like(audio, dtype=np.float32)
        if on_progress:
            on_progress(1.0)
        return zeros, zeros

    norm_scale = 0.95 / peak if peak > 0.95 else 1.0
    mix_norm = mix * norm_scale

    trim = MDX_N_FFT // 2
    chunk_size = MDX_HOP_LENGTH * (MDX_DIM_T - 1)  # 261120
    gen_size = chunk_size - 2 * trim  # 254976
    pad_end = gen_size + trim - (n_samples % gen_size)

    mixture = np.concatenate(
        (
            np.zeros((2, trim), dtype=np.float32),
            mix_norm,
            np.zeros((2, pad_end), dtype=np.float32),
        ),
        axis=1,
    )

    step = max(1, int((1.0 - overlap) * chunk_size))
    total_len = mixture.shape[1]
    result = np.zeros((2, total_len), dtype=np.float32)
    divider = np.zeros((2, total_len), dtype=np.float32)

    starts = _compute_chunk_starts(total_len, chunk_size, step)
    total_chunks = max(1, len(starts))
    use_window = overlap > 0.0 and total_chunks > 1
    chunk_win = np.hanning(chunk_size).astype(np.float32)[None, :] if use_window else None

    for idx, start in enumerate(starts, start=1):
        end = min(start + chunk_size, total_len)
        actual = end - start
        chunk = mixture[:, start:end]
        if actual < chunk_size:
            chunk = np.concatenate((chunk, np.zeros((2, chunk_size - actual), dtype=np.float32)), axis=1)

        spec = stft_mdx(chunk, n_fft=MDX_N_FFT, hop_length=MDX_HOP_LENGTH, dim_f=MDX_DIM_F)
        spec[:, :, :3, :] = 0.0
        pred_spec = session.run(None, {input_name: spec})[0]
        pred_wave = istft_mdx(pred_spec, n_fft=MDX_N_FFT, hop_length=MDX_HOP_LENGTH, target_len=chunk_size)

        if chunk_win is not None and actual == chunk_size:
            result[:, start:end] += pred_wave * chunk_win
            divider[:, start:end] += chunk_win
        else:
            result[:, start:end] += pred_wave[:, :actual]
            divider[:, start:end] += 1.0

        if on_progress:
            on_progress(min(1.0, idx / total_chunks))

    demixed = result / np.maximum(divider, 1e-8)
    inst_norm = demixed[:, trim : trim + n_samples]

    # Rescale back to original amplitude and derive isolated vocals by phase-aligned subtraction
    inv_scale = 1.0 / norm_scale
    instrumental = inst_norm * inv_scale
    vocals = mix - instrumental * MDX_COMPENSATE

    inst_out = np.clip(instrumental.T, -0.99, 0.99).astype(np.float32)
    vocals_out = np.clip(vocals.T, -0.99, 0.99).astype(np.float32)
    return inst_out, vocals_out
