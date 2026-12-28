import pytest
from jarvis import media_generation as media


def test_capabilities_disabled_by_default(monkeypatch):
    monkeypatch.setattr(media, "env", lambda k, d="": {"JARVIS_MEDIA_PROVIDER":"disabled"}.get(k, d))
    result = media.capabilities()
    assert result["enabled"] is False
    assert result["configured"] is False


def test_submit_requires_allowlisted_model(monkeypatch):
    monkeypatch.setattr(media, "_models", lambda surface: ["img-model"] if surface == "image" else [])
    with pytest.raises(ValueError, match="lista autorizada"):
        media.submit("image", "not-allowed", "A calm landscape in watercolor")


def test_video_duration_is_bounded(monkeypatch):
    monkeypatch.setattr(media, "_models", lambda surface: ["vid-model"] if surface == "video" else [])
    monkeypatch.setattr(media, "capabilities", lambda: {"enabled": True})
    with pytest.raises(ValueError, match="Duração"):
        media.submit("video", "vid-model", "A paper boat floating on a pond", duration_seconds=7)


def test_submit_sends_key_only_server_side(monkeypatch):
    monkeypatch.setattr(media, "_models", lambda surface: ["img-model"])
    monkeypatch.setattr(media, "capabilities", lambda: {"enabled": True})
    monkeypatch.setattr(media, "_base_url", lambda: "https://media.example/api/")
    monkeypatch.setattr(media, "env", lambda k, d="": "secret-test" if k == "JARVIS_MEDIA_API_KEY" else d)
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"request_id":"abc-123", "status":"queued"}
    captured = {}
    def fake_post(url, **kwargs):
        captured.update(url=url, **kwargs)
        return Response()
    monkeypatch.setattr(media.requests, "post", fake_post)
    result = media.submit("image", "img-model", "A lighthouse on a rocky coast")
    assert result["id"] == "abc-123"
    assert captured["headers"]["Authorization"] == "Key secret-test"
    assert "secret-test" not in str(result)
    assert captured["json"]["model"] == "img-model"


def test_status_filters_non_https_urls(monkeypatch):
    monkeypatch.setattr(media, "_base_url", lambda: "https://media.example/api/")
    monkeypatch.setattr(media, "env", lambda k, d="": "secret-test" if k == "JARVIS_MEDIA_API_KEY" else d)
    class Response:
        def raise_for_status(self): pass
        def json(self): return {"status":"completed", "outputs":[{"url":"https://cdn.example/out.png"},{"url":"http://unsafe.example/x"}]}
    monkeypatch.setattr(media.requests, "get", lambda *a, **k: Response())
    result = media.task_status("abc-123")
    assert result["status"] == "completed"
    assert result["media_urls"] == ["https://cdn.example/out.png"]


def test_media_api_requires_explicit_confirmation_and_lists_capabilities(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import jarvis.main as main
    import jarvis.database as db
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "media_api.db"))
    monkeypatch.setattr(media, "env", lambda k, d="": d)
    main.app.dependency_overrides[main.verify_token] = lambda: True
    try:
        with TestClient(main.app) as client:
            caps = client.get("/api/media/capabilities")
            assert caps.status_code == 200
            assert caps.json()["enabled"] is False
            pending = client.post("/api/media/generate", json={"surface":"image", "model":"img", "prompt":"A quiet forest in soft morning light"})
            assert pending.status_code == 200
            assert pending.json()["approval_required"] is True
    finally:
        main.app.dependency_overrides.clear()


def test_media_api_submits_and_persists_metadata(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    import jarvis.main as main
    import jarvis.database as db
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "media_flow.db"))
    monkeypatch.setattr(media, "submit", lambda *a, **k: {"id":"provider-77", "surface":"image", "model":"img-model", "status":"queued", "submitted_at":"2026-12-21T00:00:00+00:00"})
    monkeypatch.setattr(media, "task_status", lambda task_id: {"id":task_id, "status":"completed", "progress":100, "media_urls":["https://cdn.example/image.png"], "error":None})
    main.app.dependency_overrides[main.verify_token] = lambda: True
    try:
        with TestClient(main.app) as client:
            submitted = client.post("/api/media/generate", json={"surface":"image", "model":"img-model", "prompt":"A quiet forest in soft morning light", "confirmed":True})
            assert submitted.status_code == 200
            local_id = submitted.json()["local_id"]
            status = client.get(f"/api/media/tasks/{local_id}")
            assert status.status_code == 200
            assert status.json()["status"] == "completed"
            assert status.json()["media_urls"] == ["https://cdn.example/image.png"]
            history = client.get("/api/media/history").json()["tasks"]
            assert len(history) == 1 and history[0]["id"] == local_id
    finally:
        main.app.dependency_overrides.clear()
