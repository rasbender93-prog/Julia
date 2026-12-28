from fastapi.testclient import TestClient
from jarvis import cinematic_studio
import jarvis.main as main
import jarvis.database as db


def test_cinematic_plan_has_scene_prompts_and_3d_manifest():
    plan = cinematic_studio.make_plan(
        "Energia solar", "Explicar como painéis solares convertem luz em eletricidade.", 90, "engineering"
    )
    assert len(plan["beats"]) == 5
    assert all(scene["image_prompt"] and scene["video_prompt"] for scene in plan["beats"])
    assert "3d_gaussian_splats" in plan["asset_manifest"]
    assert "não é malha CAD" in plan["asset_manifest"]["3d_gaussian_splats"]["limitation"]
    assert "ainda dependem" in plan["automation_status"]


def test_connectivity_endpoint_discloses_shared_server_and_no_secrets(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "connectivity.db"))
    main.app.dependency_overrides[main.verify_token] = lambda: True
    try:
        with TestClient(main.app) as client:
            response = client.get("/api/system/connectivity")
            assert response.status_code == 200
            payload = response.json()
            assert payload["version"] == "6.8.0"
            assert "mesmo servidor" in payload["storage"]
            assert "não implementada" in payload["sync_mode"]
            assert "JARVIS_MEDIA_API_KEY" not in str(payload)
            sw = client.get("/sw.js")
            assert sw.status_code == 200
            assert sw.headers.get("service-worker-allowed") == "/"
    finally:
        main.app.dependency_overrides.clear()


def test_pwa_shell_excludes_api_routes_from_cache():
    from pathlib import Path
    sw = Path("jarvis/static/sw.js").read_text()
    assert 'u.pathname.startsWith("/api/")' in sw
    assert "jarvis-shell-v52" in sw
