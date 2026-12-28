"""JARVIS desktop launcher for packaged Windows builds."""
from __future__ import annotations
import logging, os, sys, threading, time, webbrowser
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent)).resolve()
    return Path(__file__).resolve().parent


def configure_user_data() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "JARVIS"
    base.mkdir(parents=True, exist_ok=True)
    env_file = base / ".env"
    if not env_file.exists():
        import secrets
        env_file.write_text(
            "JARVIS_HOST=127.0.0.1\nJARVIS_PORT=8765\n"
            f"JARVIS_ACCESS_TOKEN={secrets.token_urlsafe(36)}\n"
            f'JARVIS_DB="{base / "jarvis.db"}"\n', encoding="utf-8")
    os.environ.setdefault("JARVIS_HOST", "127.0.0.1")
    os.environ.setdefault("JARVIS_PORT", "8765")
    os.environ.setdefault("JARVIS_DB", str(base / "jarvis.db"))
    logging.basicConfig(filename=base / "jarvis.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    return base


def main() -> int:
    root = app_root()
    os.chdir(root)
    configure_user_data()
    try:
        import uvicorn
        from jarvis.main import app
    except Exception:
        logging.exception("Falha ao carregar o JARVIS")
        return 1
    def open_browser():
        time.sleep(1.8)
        webbrowser.open("http://127.0.0.1:8765")
    threading.Thread(target=open_browser, daemon=True).start()
    logging.info("JARVIS 6.8.1 iniciado em loopback")
    try:
        uvicorn.run(app, host="127.0.0.1", port=8765, log_level="warning")
    except Exception:
        logging.exception("Falha no servidor local")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
