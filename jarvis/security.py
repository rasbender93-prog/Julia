import secrets
from fastapi import Header, HTTPException
from .config import ACCESS_TOKEN

def verify_token(authorization: str = Header(default="")):
    if ACCESS_TOKEN.startswith("CHANGE_THIS") or len(ACCESS_TOKEN) < 24:
        raise HTTPException(503, "Configure um JARVIS_ACCESS_TOKEN forte no arquivo .env.")
    supplied = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(supplied, ACCESS_TOKEN):
        raise HTTPException(401, "Token de acesso inválido.")
    return True
