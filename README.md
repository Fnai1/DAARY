# DAARY — Local Offline Karaoke Studio

**DAARY** is a portable, single-user desktop karaoke application for Windows with offline AI vocal separation, word-by-word lyric synchronization, and a synchronized **Vocal Guide** mixer — with zero external database servers, zero accounts, and zero terminal windows.

---

## Features

- **100% Local & Serverless (SQLite):** All track metadata lives in a portable `storage/daary.db` file next to `DAARY.exe`. No PostgreSQL, Docker, or cloud services required.
- **Offline Studio AI Vocal Removal (Pure ONNX):** Uses `UVR-MDX-NET-Inst_HQ_3.onnx` directly via `onnxruntime` + NumPy STFT/iSTFT (no PyTorch, librosa, or llvmlite overhead), plus a fast CPU Mid-Side + Butterworth DSP fallback mode.
- **Word-by-Word Karaoke Lyrics (`Enhanced LRC`):** Powered by local `faster-whisper` (`small`, `int8` CPU, no PyAV/FFmpeg dependency) with character-level **Forced Alignment** when you paste lyrics, automatic section-header filtering (`[Chorus]`, `[Куплет 1]`), and auto language detection (`en`/`ru`).
- **Synchronized Vocal Guide (0–100%):** Saves both the instrumental and isolated vocal track as compressed **OGG Vorbis** stems so you can blend the original vocals in real time while singing (quick toggle with `V`).
- **Disk Hygiene:** Temporary uploaded source files in `storage/uploads/` are automatically deleted as soon as processing completes (or on error/restart).
- **Silent Desktop Experience:** Launches directly into a dark PyWebView desktop window (`console=False`) with the **Acoustic Studio Console** UI and instant **EN / RU** language switching (English by default).
- **Built-in Tools:** Drag-and-drop upload with `Artist - Title` auto-parsing, live LRC timing offset (`±0.1s`), built-in `.LRC` editor, inline metadata editing, and ZIP export (instrumental + `.LRC`).

---

## Architecture

```text
DAARY/
├── main.py                    # Silent PyWebView launcher + embedded FastAPI (console=False)
├── app/
│   ├── config.py              # Portable path resolution (source & PyInstaller EXE)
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
├── tests/                     # Unit & integration test suite (pytest)
├── DESIGN.md                  # Visual design tokens & craft rules
├── DAARY.spec                 # Slim PyInstaller build spec (console=False)
└── requirements.txt
```

---

## Getting Started (From Source)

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
Place the offline models in `storage/models/`:
- **Vocal Separator:** `storage/models/separator/UVR-MDX-NET-Inst_HQ_3.onnx`
- **Whisper ASR (`small` CTranslate2 format):** `storage/models/whisper/small/` (`config.json`, `model.bin`, `tokenizer.json`, `vocabulary.txt`)

*(If the Whisper folder is absent, `faster-whisper` automatically downloads `small` on first AI run; Fast DSP mode works completely without models.)*

### Running the App

```powershell
# Desktop window (PyWebView)
.\.venv\Scripts\python.exe main.py

# Browser mode (http://127.0.0.1:8000)
.\.venv\Scripts\python.exe main.py --web

# Self-check (SQLite + embedded server + AI models)
.\.venv\Scripts\python.exe main.py --check
```

---

## Building the Standalone Windows App (`DAARY.exe`)

```powershell
pip install pyinstaller
.\.venv\Scripts\pyinstaller.exe --clean --noconfirm DAARY.spec
```

This produces a portable folder at `dist/DAARY/` (~289 MB runtime + ~527 MB bundled offline models = ~816 MB total, `console=False` Windows GUI binary). Copy your `storage/models/` folder into `dist/DAARY/storage/models/` for 100% offline distribution.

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
