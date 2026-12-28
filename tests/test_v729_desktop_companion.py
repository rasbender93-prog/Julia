from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_companion_assets_exist_and_are_loaded_in_both_interfaces():
    js = ROOT / "jarvis/static/desktop_companion_v729.js"
    css = ROOT / "jarvis/static/desktop_companion_v729.css"
    assert js.is_file() and css.is_file()
    for page in (ROOT / "jarvis/static/index.html", ROOT / "jarvis/static/workspace.html"):
        content = page.read_text(encoding="utf-8")
        assert "desktop_companion_v729.css" in content
        assert "desktop_companion_v729.js" in content


def test_companion_is_limited_to_in_app_navigation():
    js = (ROOT / "jarvis/static/desktop_companion_v729.js").read_text(encoding="utf-8")
    assert "scrollIntoView" in js
    assert "getDisplayMedia" not in js
    assert "getUserMedia" not in js
    assert "child_process" not in js


def test_accessibility_and_reduced_motion_are_present():
    js = (ROOT / "jarvis/static/desktop_companion_v729.js").read_text(encoding="utf-8")
    css = (ROOT / "jarvis/static/desktop_companion_v729.css").read_text(encoding="utf-8")
    assert "aria-label" in js and "aria-live" in js
    assert "prefers-reduced-motion" in css
