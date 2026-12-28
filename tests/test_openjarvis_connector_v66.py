import json
from pathlib import Path

import pytest

from jarvis import openjarvis_connector as connector


class Response:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self._payload = payload or {}
    def json(self):
        return self._payload
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError("http error")


def write_config(tmp_path: Path, agent="simple", host="127.0.0.1"):
    (tmp_path / "config.toml").write_text(
        f'[agent]\ndefault_agent = "{agent}"\n[server]\nhost = "{host}"\n',
        encoding="utf-8",
    )


def test_not_configured_is_inert(monkeypatch, tmp_path):
    monkeypatch.delenv("JARVIS_OPENJARVIS_BASE_URL", raising=False)
    monkeypatch.setenv("OPENJARVIS_HOME", str(tmp_path))
    assert connector.status()["mode"] == "not_configured"


def test_rejects_non_loopback(monkeypatch, tmp_path):
    write_config(tmp_path)
    monkeypatch.setenv("OPENJARVIS_HOME", str(tmp_path))
    monkeypatch.setenv("JARVIS_OPENJARVIS_BASE_URL", "http://example.com:8000")
    assert connector.status()["mode"] == "blocked"


def test_requires_simple_agent(monkeypatch, tmp_path):
    write_config(tmp_path, agent="orchestrator")
    monkeypatch.setenv("OPENJARVIS_HOME", str(tmp_path))
    monkeypatch.setenv("JARVIS_OPENJARVIS_BASE_URL", "http://127.0.0.1:8000")
    monkeypatch.setattr(connector.requests, "get", lambda *a, **k: Response(200, {"status": "ok"}))
    result = connector.status()
    assert result["reachable"] is True
    assert result["execution_enabled"] is False


def test_local_simple_chat_sends_no_tools_or_history(monkeypatch, tmp_path):
    write_config(tmp_path)
    monkeypatch.setenv("OPENJARVIS_HOME", str(tmp_path))
    monkeypatch.setenv("JARVIS_OPENJARVIS_BASE_URL", "http://127.0.0.1:8000")
    monkeypatch.setattr(connector.requests, "get", lambda url, **kw: Response(200, {
        "status": "ok"} if url.endswith("/health") else {"data": [{"id": "local-model"}]}))
    captured = {}
    def post(url, **kwargs):
        captured.update(kwargs["json"])
        return Response(200, {"choices": [{"message": {"content": "Resposta local"}}]})
    monkeypatch.setattr(connector.requests, "post", post)
    result = connector.chat("Olá", "local-model")
    assert result["content"] == "Resposta local"
    assert captured["tools"] is None
    assert captured["messages"] == [{"role": "user", "content": "Olá"}]


def test_rejects_tool_calls_from_upstream(monkeypatch, tmp_path):
    write_config(tmp_path)
    monkeypatch.setenv("OPENJARVIS_HOME", str(tmp_path))
    monkeypatch.setenv("JARVIS_OPENJARVIS_BASE_URL", "http://127.0.0.1:8000")
    monkeypatch.setattr(connector.requests, "get", lambda url, **kw: Response(200, {
        "status": "ok"} if url.endswith("/health") else {"data": [{"id": "local-model"}]}))
    monkeypatch.setattr(connector.requests, "post", lambda *a, **k: Response(200, {
        "choices": [{"message": {"content": "", "tool_calls": [{"id": "x"}]}}]}))
    with pytest.raises(connector.OpenJarvisUnavailable):
        connector.chat("Olá", "local-model")


def test_rejects_oversized_message():
    with pytest.raises(ValueError):
        connector.chat("x" * (connector.MAX_MESSAGE_CHARS + 1))
