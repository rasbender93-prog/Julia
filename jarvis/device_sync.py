"""Local device pairing and encrypted sync-package helpers for JARVIS 5.7.

Pairing codes are one-use, short-lived capabilities. Only hashes of codes and
session tokens are persisted. This module does not open network ports.
"""
from __future__ import annotations
import base64, hashlib, json, os, secrets, sqlite3, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from .config import ROOT, env
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DB = Path(env("JARVIS_SYNC_DB", str(ROOT / "data" / "sync_ledger.sqlite"))).expanduser().resolve()
PAIR_TTL_SECONDS = 600
PBKDF2_ITERATIONS = 310_000

def _now(): return datetime.now(timezone.utc)
def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=10); c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS paired_devices(
      device_id TEXT PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT NOT NULL,
      created_at TEXT NOT NULL, last_seen TEXT, revoked_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS pairing_codes(
      code_hash TEXT PRIMARY KEY, expires_at TEXT NOT NULL, created_at TEXT NOT NULL,
      consumed_at TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS pairing_attempts(
      client_key TEXT PRIMARY KEY, window_started TEXT NOT NULL, attempts INTEGER NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS sync_conflicts(
      conflict_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      local_version INTEGER NOT NULL, remote_version INTEGER NOT NULL,
      summary TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open',
      decision TEXT, created_at TEXT NOT NULL, resolved_at TEXT)""")
    return c

def _digest(value: str) -> str: return hashlib.sha256(value.encode()).hexdigest()
def create_pairing_code() -> dict:
    code = f"{secrets.randbelow(100_000_000):08d}"
    now = _now(); expires = now + timedelta(seconds=PAIR_TTL_SECONDS)
    with _connect() as c:
        c.execute("DELETE FROM pairing_codes WHERE expires_at < ? OR consumed_at IS NOT NULL", (now.isoformat(),))
        c.execute("INSERT INTO pairing_codes(code_hash,expires_at,created_at) VALUES(?,?,?)",
                  (_digest(code), expires.isoformat(), now.isoformat()))
    return {"code": code, "expires_at": expires.isoformat(), "expires_in_seconds": PAIR_TTL_SECONDS,
            "single_use": True, "note": "Compartilhe somente com o dispositivo que deseja autorizar."}

def redeem_pairing_code(code: str, name: str, client_key: str = "local") -> dict:
    if not isinstance(code, str) or len(code) != 8 or not code.isdigit(): raise ValueError("Código de pareamento inválido ou expirado.")
    name = (name or "").strip()
    if not name or len(name) > 80: raise ValueError("Nome do dispositivo deve ter entre 1 e 80 caracteres.")
    now = _now(); token = secrets.token_urlsafe(32); did = str(uuid.uuid4())
    client_key = (client_key or "unknown")[:120]
    with _connect() as c:
        attempt = c.execute("SELECT * FROM pairing_attempts WHERE client_key=?", (client_key,)).fetchone()
        if attempt and datetime.fromisoformat(attempt['window_started']) + timedelta(minutes=10) > now and attempt['attempts'] >= 10:
            raise ValueError("Muitas tentativas de pareamento. Aguarde 10 minutos.")
        if not attempt or datetime.fromisoformat(attempt['window_started']) + timedelta(minutes=10) <= now:
            c.execute("INSERT OR REPLACE INTO pairing_attempts(client_key,window_started,attempts) VALUES(?,?,1)", (client_key, now.isoformat()))
        else:
            c.execute("UPDATE pairing_attempts SET attempts=attempts+1 WHERE client_key=?", (client_key,))
        c.commit()  # Persist failed-attempt counters even when the code check raises.
        row = c.execute("SELECT * FROM pairing_codes WHERE code_hash=? AND consumed_at IS NULL", (_digest(code),)).fetchone()
        if not row or datetime.fromisoformat(row['expires_at']) <= now: raise ValueError("Código de pareamento inválido ou expirado.")
        c.execute("DELETE FROM pairing_attempts WHERE client_key=?", (client_key,))
        cur = c.execute("UPDATE pairing_codes SET consumed_at=? WHERE code_hash=? AND consumed_at IS NULL", (now.isoformat(), _digest(code)))
        if cur.rowcount != 1: raise ValueError("Código já utilizado.")
        c.execute("INSERT INTO paired_devices(device_id,name,token_hash,created_at,last_seen) VALUES(?,?,?,?,?)",
                  (did, name, _digest(token), now.isoformat(), now.isoformat()))
    return {"device_id": did, "device_name": name, "session_token": token,
            "warning": "Guarde o token com segurança; ele será exibido somente nesta resposta."}

def authenticate_device(token: str) -> dict | None:
    if not token: return None
    with _connect() as c:
        row = c.execute("SELECT device_id,name FROM paired_devices WHERE token_hash=? AND revoked_at IS NULL", (_digest(token),)).fetchone()
        if not row: return None
        c.execute("UPDATE paired_devices SET last_seen=? WHERE device_id=?", (_now().isoformat(), row['device_id']))
        return dict(row)

def list_devices() -> list[dict]:
    with _connect() as c:
        return [dict(r) for r in c.execute("SELECT device_id,name,created_at,last_seen,revoked_at FROM paired_devices ORDER BY created_at DESC")]

def revoke_device(device_id: str) -> bool:
    try: did = str(uuid.UUID(device_id))
    except Exception: raise ValueError("Identificador de dispositivo inválido.")
    with _connect() as c:
        cur = c.execute("UPDATE paired_devices SET revoked_at=? WHERE device_id=? AND revoked_at IS NULL", (_now().isoformat(), did))
        return cur.rowcount == 1

def encrypt_bundle(bundle: dict, passphrase: str) -> dict:
    if not isinstance(passphrase, str) or len(passphrase) < 12: raise ValueError("Use uma frase-senha com pelo menos 12 caracteres.")
    raw = json.dumps(bundle, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    salt, nonce = os.urandom(16), os.urandom(12)
    key = hashlib.pbkdf2_hmac("sha256", passphrase.encode(), salt, PBKDF2_ITERATIONS, dklen=32)
    ciphertext = AESGCM(key).encrypt(nonce, raw, b"JARVIS-SYNC-ENC-v1")
    enc = lambda b: base64.urlsafe_b64encode(b).decode().rstrip("=")
    return {"format":"jarvis-sync-encrypted-v1", "kdf":"PBKDF2-HMAC-SHA256", "iterations":PBKDF2_ITERATIONS,
            "cipher":"AES-256-GCM", "salt":enc(salt), "nonce":enc(nonce), "ciphertext":enc(ciphertext)}

def decrypt_bundle(envelope: dict, passphrase: str) -> dict:
    if not isinstance(envelope, dict) or envelope.get("format") != "jarvis-sync-encrypted-v1": raise ValueError("Envelope criptográfico inválido.")
    if envelope.get("iterations") != PBKDF2_ITERATIONS: raise ValueError("Parâmetros criptográficos não suportados.")
    dec = lambda s: base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    try:
        key = hashlib.pbkdf2_hmac("sha256", passphrase.encode(), dec(envelope["salt"]), PBKDF2_ITERATIONS, dklen=32)
        raw = AESGCM(key).decrypt(dec(envelope["nonce"]), dec(envelope["ciphertext"]), b"JARVIS-SYNC-ENC-v1")
        value = json.loads(raw)
        if not isinstance(value, dict): raise ValueError()
        return value
    except Exception: raise ValueError("Não foi possível descriptografar: frase-senha incorreta ou pacote alterado.")

def create_conflict(entity_type: str, entity_id: str, local_version: int, remote_version: int, summary: str) -> dict:
    if entity_type not in {"note","task","preference"} or not entity_id or len(entity_id)>120: raise ValueError("Entidade inválida.")
    if min(local_version,remote_version)<0: raise ValueError("Versões inválidas.")
    cid=str(uuid.uuid4()); now=_now().isoformat(); summary=(summary or "Conflito de versões").strip()[:500]
    with _connect() as c:
        c.execute("INSERT INTO sync_conflicts(conflict_id,entity_type,entity_id,local_version,remote_version,summary,created_at) VALUES(?,?,?,?,?,?,?)",
                  (cid,entity_type,entity_id,local_version,remote_version,summary,now))
    return {"conflict_id":cid,"status":"open","entity_type":entity_type,"entity_id":entity_id,"local_version":local_version,"remote_version":remote_version,"summary":summary}

def list_conflicts():
    with _connect() as c: return [dict(r) for r in c.execute("SELECT * FROM sync_conflicts ORDER BY created_at DESC")]
def resolve_conflict(conflict_id: str, decision: str) -> dict:
    if decision not in {"keep_local","defer"}: raise ValueError("Decisão deve ser keep_local ou defer; aplicação remota automática não é permitida.")
    with _connect() as c:
        row=c.execute("SELECT * FROM sync_conflicts WHERE conflict_id=?",(conflict_id,)).fetchone()
        if not row: raise ValueError("Conflito não encontrado.")
        if row['status'] != 'open': raise ValueError("Conflito já foi revisado.")
        status='resolved' if decision=='keep_local' else 'deferred'
        c.execute("UPDATE sync_conflicts SET status=?,decision=?,resolved_at=? WHERE conflict_id=?",(status,decision,_now().isoformat(),conflict_id))
        return {"conflict_id":conflict_id,"status":status,"decision":decision,"note":"Nenhum dado remoto foi aplicado automaticamente."}
