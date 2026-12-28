from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_julia_avatar_and_supervised_app_panel_are_present():
    js = (ROOT / "jarvis/static/desktop_companion_v729.js").read_text(encoding="utf-8")
    css = (ROOT / "jarvis/static/desktop_companion_v729.css").read_text(encoding="utf-8")
    assert "JULIA" in js
    assert "j730-app-list" in js
    assert "/api/v730/desktop/apps" in js
    assert "confirmed:true" in js
    assert "drop-shadow" in css


def test_app_bridge_lists_names_without_exposing_paths():
    main = (ROOT / "jarvis/main.py").read_text(encoding="utf-8")
    assert '@app.get("/api/v730/desktop/apps")' in main
    assert 'allowed_apps().keys()' in main
    assert '"mode": "allowlist"' in main


def test_julia_does_not_inject_arbitrary_input_or_capture_screen():
    js = (ROOT / "jarvis/static/desktop_companion_v729.js").read_text(encoding="utf-8")
    assert "pyautogui" not in js.lower()
    assert "getDisplayMedia" not in js
    assert "getUserMedia" not in js
    assert "eval(" not in js
