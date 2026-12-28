"""JARVIS 7.1: official-provider connector registry and consent-gated shared history.
Live OAuth/API adapters remain disabled until an official provider API is configured.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json

@dataclass(frozen=True)
class Connector:
    provider_id: str
    label: str
    connection_mode: str
    status: str = 'not_configured'
    requires_user_authorization: bool = True
    shared_history: bool = False

CONNECTORS = (
    Connector('openai', 'OpenAI / ChatGPT', 'official_api_or_export'),
    Connector('anthropic', 'Anthropic / Claude', 'official_api_or_export'),
    Connector('google', 'Google / Gemini', 'official_api_or_export'),
    Connector('microsoft', 'Microsoft', 'official_api_or_export'),
)

def list_connectors():
    return [asdict(x) for x in CONNECTORS]

def prepare_shared_history(provider_id: str, title: str, content: str, *, user_authorized: bool,
                           include_in_jarvis_memory: bool = False) -> dict:
    known = {x.provider_id for x in CONNECTORS}
    if provider_id not in known: raise ValueError('Conector não reconhecido.')
    if not user_authorized: raise PermissionError('Autorização explícita necessária.')
    if not title.strip() or not content.strip(): raise ValueError('Título e conteúdo são obrigatórios.')
    if len(content) > 2_000_000: raise ValueError('Histórico acima do limite de importação.')
    return {'provider_id': provider_id, 'title': title.strip()[:180], 'content': content,
            'sha256': hashlib.sha256(content.encode()).hexdigest(),
            'created_at': datetime.now(timezone.utc).isoformat(),
            'status': 'awaiting_review', 'include_in_jarvis_memory': bool(include_in_jarvis_memory),
            'execution_enabled': False}

def export_context_bundle(messages: list[dict], *, user_authorized: bool) -> dict:
    if not user_authorized: raise PermissionError('Autorização explícita necessária.')
    clean=[]
    for item in messages[:500]:
        role=str(item.get('role',''))
        content=str(item.get('content',''))
        if role not in {'user','assistant','system'} or len(content)>12000:
            raise ValueError('Registro de histórico inválido.')
        clean.append({'role':role,'content':content})
    payload={'schema':'jarvis.shared-context.v1','messages':clean,
             'created_at':datetime.now(timezone.utc).isoformat()}
    payload['sha256']=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
    return payload
