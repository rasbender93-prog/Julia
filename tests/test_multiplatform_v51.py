import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_manifest_is_standalone_and_multiplatform():
    data=json.loads((ROOT/"jarvis/static/manifest.webmanifest").read_text())
    assert data["display"]=="standalone"
    assert data["orientation"]=="any"
    assert data["shortcuts"]

def test_interface_exposes_install_and_device_advice():
    html=(ROOT/"jarvis/static/index.html").read_text()
    js=(ROOT/"jarvis/static/app.js").read_text()
    assert 'id="installApp"' in html
    assert 'id="deviceMode"' in html
    assert "beforeinstallprompt" in js
    assert "appinstalled" in js

def test_service_worker_never_caches_api_calls():
    sw=(ROOT/"jarvis/static/sw.js").read_text()
    assert 'u.pathname.startsWith("/api/")' in sw
    assert 'jarvis-shell-v52' in sw

def test_multiplatform_guide_mentions_all_targets():
    guide=(ROOT/"JARVIS_5_1_MULTIPLATFORM.md").read_text()
    for target in ("Android","Tablet Android","Windows 10/11","HTTPS","PWA"):
        assert target in guide
