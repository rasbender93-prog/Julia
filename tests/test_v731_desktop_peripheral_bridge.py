from pathlib import Path
from jarvis.desktop_peripheral_v731 import adapter_catalog

ROOT = Path(__file__).resolve().parents[1]


def test_adapter_catalog_is_explicitly_template_only_and_read_only():
    data = adapter_catalog()
    assert data["protocol"] == "JARVIS-Desktop-Peripheral/1"
    assert data["mode"] == "catalog_only"
    assert len(data["adapters"]) >= 5
    assert all(x["status"] == "template_only" for x in data["adapters"])
    assert all(x["write_actions"] == [] for x in data["adapters"])
    assert data["security"]["external_writes_enabled"] is False
    assert data["security"]["arbitrary_shell_enabled"] is False


def test_api_route_and_julia_catalog_panel_are_present():
    main = (ROOT / "jarvis/main.py").read_text(encoding="utf-8")
    js = (ROOT / "jarvis/static/desktop_companion_v729.js").read_text(encoding="utf-8")
    assert '@app.get("/api/v731/desktop/adapters")' in main
    assert "/api/v731/desktop/adapters" in js
    assert "INTERFACES / PERIFÉRICOS" in js
    assert "MODELO" in js
