"""Passive local configuration checks inspired by defensive security review."""
from __future__ import annotations
import os
from .config import ACCESS_TOKEN, HOST, env

def passive_security_audit() -> dict:
    findings=[]
    if ACCESS_TOKEN.startswith("CHANGE_THIS") or len(ACCESS_TOKEN)<24:
        findings.append({"severity":"high","id":"default_access_token","message":"Defina um token longo e exclusivo."})
    origins=[x.strip() for x in env("JARVIS_ALLOWED_ORIGINS","").split(";") if x.strip()]
    if "*" in origins:
        findings.append({"severity":"high","id":"wildcard_cors","message":"Evite CORS com origem curinga."})
    if HOST in {"0.0.0.0","::"}:
        findings.append({"severity":"review","id":"network_bind_all","message":"Servidor escuta em todas as interfaces; use rede privada/VPN e firewall."})
    if os.getenv("JARVIS_MEDIA_API_KEY"):
        findings.append({"severity":"info","id":"media_secret_configured","message":"Credencial de mídia configurada; mantenha-a fora de logs e repositórios."})
    return {"mode":"passive_configuration_review","active_scanning":False,
      "findings":findings,"checks_run":["token_strength","cors_origins","bind_address","secret_presence"],
      "note":"Não testa, explora ou acessa sistemas externos."}
