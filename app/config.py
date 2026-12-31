"""Configuration for DAARY 2.0 standalone desktop karaoke application."""
from __future__ import annotations

import os
import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    RESOURCE_DIR = Path(__file__).resolve().parent.parent
    BASE_DIR = RESOURCE_DIR

SERVER_HOST = os.getenv("DAARY_SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("DAARY_SERVER_PORT", "8000"))

STORAGE_DIR = BASE_DIR / "storage"
DB_PATH = STORAGE_DIR / "daary.db"
LOG_PATH = STORAGE_DIR / "daary.log"
UPLOADS_DIR = STORAGE_DIR / "uploads"
MEDIA_DIR = STORAGE_DIR / "media"
MODELS_DIR = STORAGE_DIR / "models"
FRONTEND_DIR = RESOURCE_DIR / "frontend"

for _d in (STORAGE_DIR, UPLOADS_DIR, MEDIA_DIR, MODELS_DIR):
    _d.mkdir(parents=True, exist_ok=True)
