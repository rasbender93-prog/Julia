"""Opt-in, loopback-only connector for the OpenJarvis simple-chat API.

The adapter deliberately supports only the upstream `simple` agent. It never
invokes a shell/CLI, supplies tools, imports skills, or forwards JARVIS history.
"""
from __future__ import annotations

import ipaddress
import os
import tomllib
from pathlib import Path
from urllib.parse import urlparse

import requests

DEFAULT_BASE_URL = "http://127.0.0.1:8000"
TIMEOUT_SECONDS = 4
MAX_MESSAGE_CHARS = 8000


class OpenJarvisUnavailable(RuntimeError):
    pass


def _base_url() -> str:
    raw = os.getenv("JARVIS_OPENJARVIS_BASE_URL", DEFAULT_BASE_URL).strip()
    parsed = urlparse(raw)
    if (parsed.scheme != "http" or not parsed.hostname or parsed.port is None
            or parsed.username or parsed.password or parsed.path not in ("", "/")
            or parsed.query or parsed.fragment):
        raise OpenJarvisUnavailable("URL inválida: use HTTP local em 127.0.0.1 ou localhost.")
    host = parsed.hostname.lower()
    try:
        is_loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        is_loopback = host == "localhost"
    if not is_loopback:
        raise OpenJarvisUnavailable("Por segurança, o conector aceita somente serviço local (loopback).")
    return f"http://[{host}]:{parsed.port}" if ":" in host else f"http://{host}:{parsed.port}"


def _config_path() -> Path:
    home = Path(os.getenv("OPENJARVIS_HOME", str(Path.home() / ".openjarvis"))).expanduser()
    return home / "config.toml"


def _simple_agent_verified() -> tuple[bool, str]:
    path = _config_path()
    if not path.is_file():
        return False, "Configuração local do OpenJarvis não encontrada."
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False, "Não foi possível validar a configuração do OpenJarvis."
    agent = data.get("agent", {}).get("default_agent")
    server_host = str(data.get("server", {}).get("host", "127.0.0.1"))
    try:
        server_loopback = ipaddress.ip_address(server_host).is_loopback
    except ValueError:
        server_loopback = server_host.lower() == "localhost"
    if agent != "simple":
        return False, "O agente padrão não está definido como 'simple'; execução bloqueada."
    if not server_loopback:
        return False, "O servidor OpenJarvis não está limitado ao loopback; execução bloqueada."
    return True, "Agente simple e servidor local verificados."


def status() -> dict:
    explicitly_configured = bool(os.getenv("JARVIS_OPENJARVIS_BASE_URL", "").strip())
    if not explicitly_configured and not _config_path().is_file():
        return {"configured": False, "reachable": False, "execution_enabled": False,
                "mode": "not_configured", "models": [], "history_forwarded": False,
                "tools_enabled": False, "base_url": None}
    try:
        base = _base_url()
    except OpenJarvisUnavailable as exc:
        return {"configured": explicitly_configured, "reachable": False, "execution_enabled": False,
                "mode": "blocked", "reason": str(exc)}
    verified, reason = _simple_agent_verified()
    try:
        response = requests.get(base + "/health", timeout=TIMEOUT_SECONDS, allow_redirects=False)
        reachable = response.status_code == 200
    except requests.RequestException:
        reachable = False
    models: list[str] = []
    if reachable:
        try:
            model_response = requests.get(base + "/v1/models", timeout=TIMEOUT_SECONDS, allow_redirects=False)
            if model_response.status_code == 200:
                payload = model_response.json()
                models = [str(item.get("id", "")) for item in payload.get("data", [])
                          if isinstance(item, dict) and item.get("id")][:50]
        except (requests.RequestException, ValueError, AttributeError):
            models = []
    return {"configured": True, "reachable": reachable,
            "execution_enabled": bool(reachable and verified),
            "mode": "local_simple_chat" if reachable and verified else "read_only_or_blocked",
            "models": models, "agent_verified": verified, "reason": reason,
            "history_forwarded": False, "tools_enabled": False,
            "base_url": base}


def chat(message: str, model: str | None = None) -> dict:
    if not isinstance(message, str) or not message.strip() or len(message) > MAX_MESSAGE_CHARS:
        raise ValueError(f"A mensagem deve conter entre 1 e {MAX_MESSAGE_CHARS} caracteres.")
    current = status()
    if not current.get("execution_enabled"):
        raise OpenJarvisUnavailable(current.get("reason", "OpenJarvis não está pronto para uso seguro."))
    models = current.get("models", [])
    selected = model.strip() if isinstance(model, str) and model.strip() else (models[0] if models else "")
    if not selected or selected not in models:
        raise ValueError("Modelo não listado pelo servidor OpenJarvis local.")
    base = current["base_url"]
    payload = {"model": selected, "messages": [{"role": "user", "content": message.strip()}],
               "temperature": 0.3, "max_tokens": 1200, "stream": False, "tools": None}
    try:
        response = requests.post(base + "/v1/chat/completions", json=payload,
                                 timeout=60, allow_redirects=False)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise OpenJarvisUnavailable("Falha na solicitação ao OpenJarvis local.") from exc
    choices = data.get("choices") or []
    if not choices:
        raise OpenJarvisUnavailable("O OpenJarvis não retornou uma resposta válida.")
    result_message = choices[0].get("message") or {}
    if result_message.get("tool_calls"):
        raise OpenJarvisUnavailable("Resposta com solicitação de ferramenta rejeitada pelo conector seguro.")
    content = result_message.get("content")
    if not isinstance(content, str):
        raise OpenJarvisUnavailable("Resposta do OpenJarvis em formato inesperado.")
    return {"provider": "OpenJarvis", "model": selected, "content": content,
            "local_only": True, "history_saved": False, "tools_enabled": False}
