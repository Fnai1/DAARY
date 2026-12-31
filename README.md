# DAARY — Local Offline Karaoke Studio

[![CI](https://github.com/Fnai1/DAARY/actions/workflows/ci.yml/badge.svg)](https://github.com/Fnai1/DAARY/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Fnai1/DAARY?include_prereleases&color=F0A53B)](https://github.com/Fnai1/DAARY/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-4CAF7A.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](https://www.python.org/)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2064--bit-111012.svg)](https://github.com/Fnai1/DAARY/releases/latest)

**DAARY** is a portable, single-user desktop karaoke studio for Windows with offline AI vocal separation, word-by-word lyric synchronization, and a synchronized **Vocal Guide** mixer — with zero external database servers, zero accounts, and zero terminal windows.

> **[Download Portable Windows Build (`DAARY.exe` + Bundled Offline AI Models)](https://github.com/Fnai1/DAARY/releases/latest)** — unzip and double-click `DAARY.exe`, no Python or PostgreSQL installation needed.

---

## Highlights

- **100% Local & Serverless (SQLite):** All track metadata lives in a portable `storage/daary.db` file next to `DAARY.exe` (WAL mode, Cyrillic-safe Unicode search, crash recovery).
- **Pure-ONNX Studio AI Vocal Removal (No PyTorch):** Runs `UVR-MDX-NET-Inst_HQ_3.onnx` directly on `onnxruntime` + pure-NumPy STFT/iSTFT — cutting the standalone build from **2.82 GB down to ~816 MB** (~616 MB zipped) with zero loss of separation quality, plus a fast CPU Mid-Side DSP mode.
- **Word-by-Word Karaoke Lyrics (`Enhanced LRC`):** Powered by local `faster-whisper` (`small`, `int8` CPU, no PyAV/FFmpeg DLLs) with character-level **Forced Alignment**, automatic section-header filtering (`[Chorus]`, `[Куплет 1]`), and auto language detection (`en`/`ru`).
- **Synchronized Vocal Guide (0–100%):** Saves both instrumental and isolated vocal stems as compressed **OGG Vorbis** so you can smoothly blend original vocals while singing (quick toggle with `V`).
- **Automatic Disk Hygiene:** Temporary uploaded source files in `storage/uploads/` are deleted automatically immediately after processing.
- **Silent Desktop Experience:** Launches directly into a dark PyWebView window (`console=False`) featuring the **Acoustic Studio Console** UI and instant **EN / RU** language switching (English by default).
- **Built-in Studio Tools:** Drag-and-drop upload with `Artist - Title` auto-parsing, live LRC timing nudge (`±0.1s`), built-in `.LRC` editor, inline metadata editing, and ZIP export (instrumental + `.LRC`).

---

## Quick Start (Portable Windows Release)

1. Download `DAARY-v2.0.0-win64.zip` from the [**Releases**](https://github.com/Fnai1/DAARY/releases/latest) page.
2. Extract the archive and open the `DAARY` folder.
3. Double-click **`DAARY.exe`** (no terminal window, works 100% offline).
4. Click **Add Track**, drop any `.mp3`, `.wav`, `.flac`, or `.ogg` file, and start singing.

---

## Running from Source

### Prerequisites
- **Windows 10/11** (64-bit) with Edge WebView2 Runtime (preinstalled on Windows 11)
- **Python 3.12+**

### Installation

```powershell
git clone https://github.com/Fnai1/DAARY.git
cd DAARY
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Offline AI Models (Optional for Fast DSP, Required for Studio AI)
Place the offline models inside `storage/models/`:
- **Vocal Separator:** `storage/models/separator/UVR-MDX-NET-Inst_HQ_3.onnx`
- **Whisper ASR (`small` CTranslate2 format):** `storage/models/whisper/small/` (`config.json`, `model.bin`, `tokenizer.json`, `vocabulary.txt`)

*(If the Whisper folder is absent, `faster-whisper` downloads `small` automatically on first AI use; Fast DSP mode works completely without models.)*

### Launch Commands

```powershell
# Desktop window (PyWebView)
.\.venv\Scripts\python.exe main.py

# Browser mode (http://127.0.0.1:8000)
.\.venv\Scripts\python.exe main.py --web

# Self-check (SQLite + embedded server + AI models)
.\.venv\Scripts\python.exe main.py --check
```

---

## Building `DAARY.exe`

```powershell
pip install pyinstaller
.\.venv\Scripts\pyinstaller.exe --clean --noconfirm DAARY.spec
```

This creates `dist/DAARY/` (~289 MB runtime, `console=False` Windows GUI binary). Copy your `storage/models/` folder into `dist/DAARY/storage/models/` for a fully offline portable package.

---

## Project Structure

```text
DAARY/
├── main.py                    # Silent PyWebView launcher + embedded FastAPI (console=False)
├── app/
│   ├── config.py              # Portable path resolution (source & frozen EXE)
│   ├── db.py                  # SQLite (WAL, foreign keys, Unicode py_lower, crash recovery)
│   ├── main.py                # FastAPI entrypoint & static UI serving
│   └── modules/
│       ├── mdx_onnx.py        # Pure ONNX Runtime + NumPy STFT/iSTFT MDX-Net separator
│       ├── lrc.py             # Flat Whisper loader, PyAV shim & character Forced Alignment
│       ├── dsp.py             # Audio decoding (miniaudio), OGG Vorbis dual-stem export, upload cleanup
│       ├── catalog.py         # Library search, metadata PATCH, delete & system status
│       └── media.py           # HTTP 206 Range streaming (/audio & /vocals), LRC editor & ZIP export
├── frontend/
│   ├── index.html             # 3-screen studio layout (Library / Player / Create Karaoke)
│   ├── styles.css             # Acoustic Studio Console design system
│   └── app.js                 # EN/RU i18n, Web Audio dual-stem Vocal Guide & 60 FPS LRC sweep
├── tests/                     # Automated pytest suite
├── DESIGN.md                  # Visual design tokens & craft rules
├── DAARY.spec                 # Slim PyInstaller build spec (console=False)
└── requirements.txt
```

---

## Keyboard Shortcuts (Player)

| Key | Action |
|---|---|
| `Space` | Play / Pause |
| `←` / `→` | Seek −5s / +5s |
| `V` | Toggle Vocal Guide mute / restore |
| `Esc` | Close active modal |

---

## Running Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## License

Released under the [MIT License](LICENSE).
