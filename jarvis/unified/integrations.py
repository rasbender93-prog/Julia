import os
from urllib.parse import urlparse
import requests

def _safe_base_url(value: str, name: str) -> str | None:
    if not value:
        return None
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError(f"{name} deve ser URL HTTP(S) sem credenciais embutidas.")
    return value.rstrip("/")

class ServiceBoundary:
    def __init__(self, name: str, env_key: str, default: str = ""):
        self.name = name
        self.base_url = _safe_base_url(os.getenv(env_key, default), name)

    def status(self) -> dict:
        if not self.base_url:
            return {"configured": False, "reachable": False, "mode": "not_configured"}
        try:
            # Root probe only. No undocumented health or application API route is assumed.
            response = requests.get(self.base_url + "/", timeout=4, allow_redirects=False)
            return {
                "configured": True, "reachable": response.status_code < 500,
                "status_code": response.status_code,
                "mode": "root_probe_only",
                "api_contract_verified": False,
            }
        except requests.RequestException as exc:
            return {"configured": True, "reachable": False, "mode": "root_probe_only",
                    "error": type(exc).__name__}

def integration_status() -> dict:
    return {
        "nomad": ServiceBoundary("NOMAD", "JARVIS_NOMAD_BASE_URL").status(),
        "mirofish": ServiceBoundary("MiroFish", "JARVIS_MIROFISH_BASE_URL").status(),
        "knowledge_policy": "RAG retrieval remains disabled until the installed service API contract is verified.",
        "simulation_policy": "MiroFish simulation submission remains disabled until a versioned API contract and explicit approval are configured.",
    }
