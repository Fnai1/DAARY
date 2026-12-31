"""DAARY 2.0 Silent Desktop Launcher (console=False PyWebView + Embedded FastAPI + Local SQLite)."""
from __future__ import annotations

import argparse
import logging
import os
import socket
import sys
import threading
import time
import urllib.request

import uvicorn

from app.config import LOG_PATH, SERVER_HOST, SERVER_PORT
from app.db import init_database
from app.main import app


def _setup_safe_streams_and_logging() -> logging.Logger:
    """Guard None stdout/stderr in PyInstaller console=False builds and log to storage/daary.log."""
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    fh = logging.FileHandler(str(LOG_PATH), encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))

    logger = logging.getLogger("daary")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        logger.addHandler(fh)

    for uv_name in ("uvicorn", "uvicorn.error"):
        uv_log = logging.getLogger(uv_name)
        uv_log.setLevel(logging.WARNING)
        if not uv_log.handlers:
            uv_log.addHandler(fh)
    return logger


def _pick_free_port(host: str, preferred_port: int, attempts: int = 20) -> int:
    for offset in range(attempts):
        port = preferred_port + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
                return port
            except OSError:
                continue
    return preferred_port


_NO_PROXY_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _wait_for_server(url: str, thread: threading.Thread | None = None, timeout_sec: float = 15.0) -> bool:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        if thread is not None and not thread.is_alive():
            return False
        try:
            with _NO_PROXY_OPENER.open(url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.12)
    return False


def main() -> None:
    logger = _setup_safe_streams_and_logging()

    parser = argparse.ArgumentParser(description="DAARY 2.0 Standalone Karaoke Studio")
    parser.add_argument("--web", action="store_true", help="Run embedded HTTP server only (no desktop window)")
    parser.add_argument("--check", action="store_true", help="Verify local SQLite DB, models, and embedded server, then exit")
    args = parser.parse_args()

    logger.info("Initializing local SQLite storage...")
    init_database()
    port = _pick_free_port(SERVER_HOST, SERVER_PORT)
    url = f"http://{SERVER_HOST}:{port}"
    logger.info("Using local endpoint %s", url)

    if args.web:
        print(f"[DAARY] Web mode: {url}", flush=True)
        config = uvicorn.Config(app, host=SERVER_HOST, port=port, log_config=None, access_log=False)
        uvicorn.Server(config).run()
        return

    server_config = uvicorn.Config(app, host=SERVER_HOST, port=port, log_config=None, access_log=False)
    server = uvicorn.Server(server_config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    if not _wait_for_server(f"{url}/api/v1/system/status", thread=thread):
        logger.error("Timed out waiting for embedded FastAPI server on %s", url)
        server.should_exit = True
        raise SystemExit(1)

    if args.check:
        with _NO_PROXY_OPENER.open(f"{url}/api/v1/system/status", timeout=3.0) as resp:
            body = resp.read().decode("utf-8")
        logger.info("Self-check OK: %s", body)
        print(f"[DAARY] Self-check OK: {body}", flush=True)
        server.should_exit = True
        thread.join(timeout=3.0)
        return

    try:
        import webview

        logger.info("Opening desktop window -> %s", url)
        webview.create_window(
            "DAARY — Local Karaoke Studio",
            url=url,
            width=1280,
            height=800,
            min_size=(1024, 680),
            background_color="#111012",
        )
        webview.start()
    except Exception as exc:
        logger.exception("Desktop window failed: %s", exc)
        raise
    finally:
        server.should_exit = True
        thread.join(timeout=1.5)
        os._exit(0)


if __name__ == "__main__":
    main()
