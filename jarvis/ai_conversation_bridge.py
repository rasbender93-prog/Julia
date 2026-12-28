"""Consent-gated bridge for conversations exported from other AI services.

No account scraping, password handling, session-cookie access, or background
reading. Providers become available only through documented APIs/connectors
that the user explicitly enables.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib

@dataclass
class Provider:
    provider_id: str
    display_name: str
    status: str = "manual_import_only"
    auth_mode: str = "user_initiated"
    enabled: bool = False

PROVIDERS = (
    Provider("chatgpt", "ChatGPT"),
    Provider("claude", "Claude"),
    Provider("gemini", "Gemini"),
    Provider("copilot", "Microsoft Copilot"),
    Provider("other", "Outro assistente"),
)

def list_providers():
    return [asdict(p) for p in PROVIDERS]

def prepare_import(provider_id: str, title: str, text: str, user_confirmed: bool=False):
    known = {p.provider_id for p in PROVIDERS}
    if provider_id not in known:
        raise ValueError("Provedor não reconhecido.")
    if not user_confirmed:
        raise PermissionError("Confirme explicitamente a importação.")
    if not title.strip() or not text.strip():
        raise ValueError("Título e conteúdo são obrigatórios.")
    if len(text) > 2_000_000:
        raise ValueError("Arquivo excede o limite de importação.")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return {
        "provider_id": provider_id,
        "title": title.strip()[:180],
        "content": text,
        "sha256": digest,
        "imported_at": datetime.now(timezone.utc).isoformat(),
        "status": "awaiting_user_review"
    }
