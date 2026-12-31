"""Module 5: LRC generation via Whisper ASR (from separated vocals) and RMS pause alignment."""
from __future__ import annotations

import difflib
import re
import sys
import types
from pathlib import Path
from typing import Any

import numpy as np

from app.config import MODELS_DIR

_whisper_model: Any = None
_NORM_RE = re.compile(r"[^\wа-яА-ЯёЁa-zA-Z0-9]+")
_LRC_TS_RE = re.compile(r"^\[\d{1,2}:\d{2}(?:\.\d{1,3})?\]")
_SECTION_HEADER_RE = re.compile(r"^\s*\[[^\]]+\]\s*$")


def _normalize_word(word: str) -> str:
    return _NORM_RE.sub("", word.lower()).replace("ё", "е")


def _detect_language_from_text(text: str) -> str | None:
    cyr = sum(1 for ch in text if "а" <= ch.lower() <= "я" or ch.lower() == "ё")
    lat = sum(1 for ch in text if "a" <= ch.lower() <= "z")
    total = cyr + lat
    if total < 6:
        return None
    if cyr / total >= 0.55:
        return "ru"
    if lat / total >= 0.55:
        return "en"
    return None


def _decode_audio_16k_mono(audio_path: Path) -> np.ndarray:
    """Decode audio via memory bytes (avoids miniaudio Unicode/Cyrillic path error -7 on Windows)."""
    import miniaudio

    raw_bytes = audio_path.read_bytes()
    decoded = miniaudio.decode(
        raw_bytes,
        output_format=miniaudio.SampleFormat.FLOAT32,
        nchannels=1,
        sample_rate=16000,
    )
    return np.frombuffer(decoded.samples, dtype=np.float32).copy()


def format_lrc_timestamp(seconds: float) -> str:
    sec = max(0.0, float(seconds))
    minutes = int(sec // 60)
    rem = sec - minutes * 60
    return f"{minutes:02d}:{rem:05.2f}"


def _load_audio_16k(audio_source: Path | np.ndarray) -> np.ndarray:
    """Return 16 kHz mono float32 PCM from either an existing ndarray or an audio file."""
    if isinstance(audio_source, np.ndarray):
        arr = np.asarray(audio_source, dtype=np.float32)
        if arr.ndim == 2:
            arr = arr.mean(axis=1)
        return np.ascontiguousarray(arr, dtype=np.float32)
    return _decode_audio_16k_mono(Path(audio_source))


def _ensure_av_stub() -> None:
    """Install a minimal 'av' stub if PyAV is excluded from the frozen bundle.

    DAARY decodes audio via miniaudio / in-memory PCM ndarrays and never invokes
    faster_whisper.audio.decode_audio(), so PyAV (78 MB of FFmpeg DLLs) is unnecessary.
    """
    if "av" in sys.modules:
        return
    try:
        __import__("av")
        return
    except Exception:
        pass

    stub = types.ModuleType("av")
    stub.__dict__["__daary_stub__"] = True
    sys.modules["av"] = stub


def get_whisper_model_dir(model_size: str = "small") -> Path | None:
    """Locate bundled flat Whisper model directory (zero HuggingFace cache duplicates)."""
    flat_dir = MODELS_DIR / "whisper" / model_size
    if (flat_dir / "model.bin").exists():
        return flat_dir

    whisper_root = MODELS_DIR / "whisper"
    if whisper_root.exists():
        for candidate in whisper_root.rglob("model.bin"):
            if (candidate.parent / "config.json").exists():
                return candidate.parent
    return None


def _get_whisper_model(model_size: str = "small"):
    global _whisper_model
    if _whisper_model is None:
        _ensure_av_stub()
        from faster_whisper import WhisperModel

        local_dir = get_whisper_model_dir(model_size)
        if local_dir is not None:
            _whisper_model = WhisperModel(
                str(local_dir),
                device="cpu",
                compute_type="int8",
                local_files_only=True,
            )
        else:
            _whisper_model = WhisperModel(
                model_size,
                device="cpu",
                compute_type="int8",
                download_root=str(MODELS_DIR / "whisper"),
            )
    return _whisper_model


def transcribe_vocals_to_lrc(audio_source: Path | np.ndarray, language: str | None = None) -> str:
    """
    Automatically recognize lyrics and timestamps from isolated vocals (or full track)
    using local faster-whisper and return formatted [mm:ss.xx] LRC text.
    """
    audio_16k = _load_audio_16k(audio_source)

    model = _get_whisper_model("small")
    lang_arg = language if language and language != "auto" else None
    segments, _info = model.transcribe(
        audio_16k,
        language=lang_arg,
        condition_on_previous_text=False,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 400, "speech_pad_ms": 200},
        word_timestamps=True,
        beam_size=5,
    )

    lines: list[str] = []
    for seg in segments:
        txt = seg.text.strip()
        if not txt:
            continue
        words = [w for w in (getattr(seg, "words", None) or []) if w.word.strip()]
        if words:
            # Split long Whisper segments into crisp karaoke lines (max 7 words or >0.65s pause)
            chunks: list[list[Any]] = []
            cur_chunk: list[Any] = []
            for w in words:
                if cur_chunk:
                    gap = float(w.start) - float(cur_chunk[-1].end)
                    if len(cur_chunk) >= 7 or gap > 0.65:
                        chunks.append(cur_chunk)
                        cur_chunk = []
                cur_chunk.append(w)
            if cur_chunk:
                chunks.append(cur_chunk)

            for ch in chunks:
                # Apply slight -0.12s lead so lyrics appear right on beat instead of lagging
                line_start = max(0.0, float(ch[0].start) - 0.12)
                line_end = max(line_start + 0.25, float(ch[-1].end) - 0.05)
                word_parts = [
                    f"<{format_lrc_timestamp(max(0.0, float(w.start) - 0.10))}>{w.word.strip()}"
                    for w in ch
                ]
                end_tag = f"<{format_lrc_timestamp(line_end)}>"
                lines.append(f"[{format_lrc_timestamp(line_start)}] {' '.join(word_parts)} {end_tag}")
            continue
        lines.append(f"[{format_lrc_timestamp(max(0.0, float(seg.start) - 0.12))}] {txt}")

    if not lines:
        return "[00:00.00] (Вокал не распознан — инструментальная композиция)\n"
    return "\n".join(lines) + "\n"


def align_word_lists(
    user_lines: list[list[str]],
    asr_words: list[tuple[str, float, float]],
    total_duration: float,
) -> str:
    """
    Character-level Forced Alignment: aligns user-provided lyric lines to Whisper
    word timestamps by matching normalized character streams (handles split/merged
    words like 'summertime' vs 'summer time' and minor ASR typos) while preserving
    exact user wording and line breaks.
    """
    flat_user: list[tuple[int, int, str, str]] = []  # (line_idx, word_idx, raw_word, norm_word)
    for li, words in enumerate(user_lines):
        for wi, raw_w in enumerate(words):
            flat_user.append((li, wi, raw_w, _normalize_word(raw_w)))

    if not flat_user:
        return "[00:00.00] (Текст песни пуст)\n"

    n_user = len(flat_user)
    starts: list[float | None] = [None] * n_user
    ends: list[float | None] = [None] * n_user

    # Build continuous character stream for user lyrics
    user_chars_list: list[str] = []
    word_char_spans: list[tuple[int, int]] = []
    for _, _, _, norm in flat_user:
        c0 = len(user_chars_list)
        if norm:
            user_chars_list.extend(norm)
        c1 = len(user_chars_list)
        word_char_spans.append((c0, c1))
    user_chars = "".join(user_chars_list)

    # Build continuous character stream for Whisper ASR with per-character timestamps
    asr_chars_list: list[str] = []
    asr_t0: list[float] = []
    asr_t1: list[float] = []
    for w_txt, s, e in asr_words:
        norm = _normalize_word(w_txt)
        if not norm:
            continue
        s_f = max(0.0, float(s))
        e_f = max(s_f + 0.04, float(e))
        L = len(norm)
        step = (e_f - s_f) / L
        for idx_c, ch in enumerate(norm):
            asr_chars_list.append(ch)
            asr_t0.append(s_f + idx_c * step)
            asr_t1.append(s_f + (idx_c + 1) * step)
    asr_chars = "".join(asr_chars_list)

    if user_chars and asr_chars:
        char_map: list[int | None] = [None] * len(user_chars)

        # Pass 1: Global reliable anchors (blocks of >= 4 matching characters)
        m1 = difflib.SequenceMatcher(None, user_chars, asr_chars, autojunk=False)
        anchors = [b for b in m1.get_matching_blocks() if b.size >= 4]
        if not anchors:
            anchors = [b for b in m1.get_matching_blocks() if b.size >= 2]

        for b in anchors:
            for off in range(b.size):
                char_map[b.a + off] = b.b + off

        # Pass 2: Local refinement inside each window between consecutive anchors
        boundaries = [(0, 0)] + [(b.a, b.b) for b in anchors] + [(len(user_chars), len(asr_chars))]
        ends_b = [(0, 0)] + [(b.a + b.size, b.b + b.size) for b in anchors] + [(len(user_chars), len(asr_chars))]
        for idx_w in range(len(boundaries) - 1):
            u_start = ends_b[idx_w][0]
            u_end = boundaries[idx_w + 1][0]
            a_start = ends_b[idx_w][1]
            a_end = boundaries[idx_w + 1][1]
            if u_end > u_start and a_end > a_start and (u_end - u_start) <= 400 and (a_end - a_start) <= 400:
                sub_m = difflib.SequenceMatcher(
                    None, user_chars[u_start:u_end], asr_chars[a_start:a_end], autojunk=False
                )
                for sb in sub_m.get_matching_blocks():
                    if sb.size >= 2:
                        for off in range(sb.size):
                            char_map[u_start + sb.a + off] = a_start + sb.b + off

        # Map matched characters back to user words
        for w_idx, (c0, c1) in enumerate(word_char_spans):
            w_len = c1 - c0
            if w_len == 0:
                continue
            matched_pairs = [(c, char_map[c]) for c in range(c0, c1) if char_map[c] is not None]
            min_hits = 1 if w_len <= 3 else max(2, int(w_len * 0.35))
            if len(matched_pairs) >= min_hits:
                first_c, first_j = matched_pairs[0]
                last_c, last_j = matched_pairs[-1]
                assert first_j is not None and last_j is not None
                span_chars = max(1, last_c - first_c + 1)
                span_sec = max(0.06, asr_t1[last_j] - asr_t0[first_j])
                char_dur = min(0.22, span_sec / span_chars)
                w_start = max(0.0, asr_t0[first_j] - (first_c - c0) * char_dur - 0.10)
                w_end = max(w_start + 0.08, asr_t1[last_j] + (c1 - 1 - last_c) * char_dur - 0.04)
                # Guard against a single word stretching across a long instrumental break
                max_word_dur = max(1.4, w_len * 0.32)
                if w_end - w_start > max_word_dur:
                    w_end = w_start + max_word_dur
                starts[w_idx] = w_start
                ends[w_idx] = w_end

    # Interpolate any remaining unmatched gaps between known anchor words
    known_indices = [idx for idx, s in enumerate(starts) if s is not None]
    if not known_indices:
        # Fallback if ASR detected zero matching words: spread over detected ASR range (or track)
        t0 = max(0.0, asr_t0[0] - 0.10) if asr_t0 else 0.5
        t1 = asr_t1[-1] if asr_t1 else max(2.0, total_duration - 0.5)
        if t1 <= t0 + 1.0:
            t0, t1 = 0.5, max(2.0, total_duration - 0.5)
        total_chars = sum(max(1, len(w[2])) for w in flat_user)
        cursor = t0
        for idx, w in enumerate(flat_user):
            dur = (t1 - t0) * (max(1, len(w[2])) / total_chars)
            starts[idx] = cursor
            ends[idx] = cursor + max(0.08, dur)
            cursor += dur
    else:
        # Fill leading unmatched words before first anchor
        first_k = known_indices[0]
        if first_k > 0:
            t_end = starts[first_k]
            assert t_end is not None
            t_start = max(0.0, t_end - min(t_end, first_k * 0.40))
            step = (t_end - t_start) / first_k if first_k else 0.3
            for idx in range(first_k):
                starts[idx] = t_start + idx * step
                ends[idx] = starts[idx] + max(0.08, step * 0.9)

        # Fill gaps between consecutive anchors
        for a, b in zip(known_indices, known_indices[1:]):
            if b - a > 1:
                t_start = ends[a] if ends[a] is not None else (starts[a] or 0.0) + 0.2
                t_end = max(t_start + 0.15, starts[b] or (t_start + 0.5))
                gap_words = flat_user[a + 1 : b]
                total_chars = sum(max(1, len(w[2])) for w in gap_words)
                # If gap is a pause between lines, anchor words belonging to line(b) right before starts[b]
                line_a = flat_user[a][0]
                line_b = flat_user[b][0]
                max_reasonable = sum(max(0.25, len(w[2]) * 0.14) for w in gap_words)
                if line_a != line_b and all(w[0] == line_b for w in gap_words) and (t_end - t_start) > max_reasonable * 1.4:
                    span_start = max(t_start, t_end - max_reasonable * 1.2)
                    span_end = t_end
                else:
                    effective_end = min(t_end, t_start + max(max_reasonable * 2.2, 1.5))
                    if t_end - effective_end > 2.5 and len(gap_words) <= 6:
                        span_start, span_end = t_start, effective_end
                    else:
                        span_start, span_end = t_start, t_end
                cursor = span_start
                for k, w in enumerate(gap_words):
                    dur = (span_end - span_start) * (max(1, len(w[2])) / total_chars)
                    starts[a + 1 + k] = cursor
                    ends[a + 1 + k] = cursor + max(0.06, min(dur, max(1.2, len(w[2]) * 0.30)))
                    cursor += dur

        # Fill trailing unmatched words after last anchor
        last_k = known_indices[-1]
        if last_k < n_user - 1:
            rem = n_user - 1 - last_k
            t_start = ends[last_k] if ends[last_k] is not None else (starts[last_k] or 0.0) + 0.25
            t_end = min(max(t_start + rem * 0.42, total_duration - 0.3), t_start + rem * 0.85)
            step = (t_end - t_start) / rem
            for k in range(rem):
                idx = last_k + 1 + k
                starts[idx] = t_start + k * step
                ends[idx] = starts[idx] + max(0.08, step * 0.9)

    # Enforce strict monotonicity so word highlights never jump backward
    prev_t = 0.0
    for i in range(n_user):
        s_i = starts[i] if starts[i] is not None else prev_t
        if s_i < prev_t:
            s_i = prev_t
        e_i = ends[i] if ends[i] is not None else (s_i + 0.15)
        if e_i < s_i + 0.05:
            e_i = s_i + 0.05
        starts[i] = s_i
        ends[i] = e_i
        prev_t = s_i

    # Reassemble Enhanced LRC preserving exact user line structure
    out_lines: list[str] = []
    pos = 0
    for words in user_lines:
        if not words:
            continue
        k = len(words)
        line_start = starts[pos] or 0.0
        line_end = ends[pos + k - 1] or (line_start + 1.0)
        parts = [f"<{format_lrc_timestamp(starts[pos + i] or line_start)}>{words[i]}" for i in range(k)]
        out_lines.append(f"[{format_lrc_timestamp(line_start)}] {' '.join(parts)} <{format_lrc_timestamp(line_end)}>")
        pos += k

    return "\n".join(out_lines) + "\n"


def align_lyrics_with_whisper(audio_source: Path | np.ndarray, lyrics_text: str, language: str | None = None) -> str:
    """Forced alignment: run Whisper word_timestamps on isolated vocals and align user lyrics."""
    raw_lines = [ln.strip() for ln in (lyrics_text or "").splitlines() if ln.strip()]
    if not raw_lines:
        return transcribe_vocals_to_lrc(audio_source, language=language)

    # Preserve already-timed LRC as-is (only real [mm:ss.xx] timestamps, not [Verse 1])
    if all(_LRC_TS_RE.match(ln) for ln in raw_lines):
        return "\n".join(raw_lines) + "\n"

    # Strip section headers like [Куплет 1], [Припев], [Chorus], [Intro] that are not sung
    cleaned_lines = [ln for ln in raw_lines if not _SECTION_HEADER_RE.match(ln)]
    if not cleaned_lines:
        cleaned_lines = raw_lines

    audio_16k = _load_audio_16k(audio_source)
    total_duration = len(audio_16k) / 16000.0

    model = _get_whisper_model("small")
    lang_arg = language if language and language != "auto" else _detect_language_from_text(" ".join(cleaned_lines))
    prompt_hint = " ".join(cleaned_lines)[:220]
    segments, _info = model.transcribe(
        audio_16k,
        language=lang_arg,
        initial_prompt=prompt_hint,
        condition_on_previous_text=False,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 400, "speech_pad_ms": 200},
        word_timestamps=True,
        beam_size=5,
    )

    asr_words: list[tuple[str, float, float]] = []
    for seg in segments:
        for w in getattr(seg, "words", None) or []:
            wt = w.word.strip()
            if wt:
                asr_words.append((wt, float(w.start), float(w.end)))

    user_lines = [[tok for tok in ln.split() if tok] for ln in cleaned_lines]
    return align_word_lists(user_lines, asr_words, total_duration)


def generate_lrc_from_pcm(
    pcm_mono: np.ndarray,
    sample_rate: int,
    lyrics_text: str,
) -> str:
    """
    Align manually provided lyric lines into [mm:ss.xx] LRC format using
    short-time RMS amplitude envelope.
    """
    raw_lines = [ln.strip() for ln in (lyrics_text or "").splitlines() if ln.strip()]
    duration_sec = len(pcm_mono) / float(sample_rate) if sample_rate > 0 else 0.0

    if not raw_lines:
        raw_lines = [
            "Инструментальное вступление",
            "Караоке-фонограмма готова (DAARY)",
        ]

    # If user already pasted valid LRC lines with timestamps, preserve them
    if all(ln.startswith("[") and "]" in ln for ln in raw_lines):
        return "\n".join(raw_lines) + "\n"

    frame_size = max(1, int(sample_rate * 0.1))
    num_frames = max(1, len(pcm_mono) // frame_size)
    trimmed = pcm_mono[: num_frames * frame_size].reshape(num_frames, frame_size)
    rms = np.sqrt(np.mean(trimmed.astype(np.float64) ** 2, axis=1) + 1e-12)

    threshold = float(np.percentile(rms, 25))
    active_indices = np.where(rms >= threshold)[0]
    if len(active_indices) > 0:
        start_sec = float(active_indices[0]) * 0.1
        end_sec = float(active_indices[-1]) * 0.1
    else:
        start_sec = 0.5
        end_sec = max(1.0, duration_sec - 0.5)

    span = max(1.0, end_sec - start_sec)
    n = len(raw_lines)
    lrc_lines: list[str] = []
    for idx, line in enumerate(raw_lines):
        ts = start_sec + (span * idx) / max(1, n)
        lrc_lines.append(f"[{format_lrc_timestamp(ts)}] {line}")

    return "\n".join(lrc_lines) + "\n"
