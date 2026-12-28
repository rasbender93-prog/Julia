"""Read-only discovery of optional external companion components."""
import os
from urllib.parse import urlparse
import requests
from .. import openjarvis_connector

SERVICES = {
    "open_llm_vtuber": ("JARVIS_VTUBER_BASE_URL", "voice_avatar"),
    "camofox": ("JARVIS_CAMOFOX_BASE_URL", "browser_read_only"),
}

def _probe(name: str, env_key: str, mode: str) -> dict:
    url = os.getenv(env_key, "").strip()
    if not url:
        return {"configured": False, "reachable": False, "mode": "not_configured"}
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        return {"configured": True, "reachable": False, "mode": "invalid_url"}
    try:
        response = requests.get(url.rstrip("/") + "/", timeout=3, allow_redirects=False)
        return {"configured": True, "reachable": response.status_code < 500,
                "status_code": response.status_code, "mode": mode,
                "contract_verified": False}
    except requests.RequestException as exc:
        return {"configured": True, "reachable": False, "mode": mode,
                "error": type(exc).__name__}

def external_capability_status() -> dict:
    return {
        "open_llm_vtuber": _probe("Open-LLM-VTuber", *SERVICES["open_llm_vtuber"]),
        "openjarvis": openjarvis_connector.status(),
        "camofox": {
            **_probe("Camofox", *SERVICES["camofox"]),
            "allowed_mode": "read_only_user_authorized",
            "stealth_fingerprint_spoofing": False,
            "proxy_rotation": False,
            "cookie_import": False,
            "note": "Navegação automatizada limitada a leitura autorizada; sem evasão de controles ou autenticação automatizada."
        },
        "handy": {
            "configured": bool(os.getenv("JARVIS_HANDY_EXECUTABLE", "").strip()),
            "reachable": None,
            "mode": "external_local_app",
            "contract_verified": False,
            "note": "Transcrição local; requer instalação e permissões explícitas do sistema operacional."
        },
        "humanizer": {
            "configured": bool(os.getenv("JARVIS_HUMANIZER_SKILL_PATH", "").strip()),
            "reachable": None,
            "mode": "external_text_review_skill",
            "contract_verified": False,
            "note": "Revisão textual opcional; conferir fatos e preservar autoria e transparência."
        },
        "integration_policy": "Adapters discover external components; OpenJarvis additionally offers an opt-in loopback-only simple-chat API. No shell, skills, or autonomous tools are executed."
    }
