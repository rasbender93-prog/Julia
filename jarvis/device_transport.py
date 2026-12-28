"""Authenticated incremental sync transport for JARVIS 5.8.

This module provides application-level device sessions over the existing HTTPS/VPN
transport. It does not open ports or configure networking. Device tokens are only
accepted for the narrowly scoped sync API.
"""
from __future__ import annotations
import base64, hashlib, json, os, secrets, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .config import ROOT, env
from . import device_sync

DB = Path(env("JARVIS_DEVICE_TRANSPORT_DB", str(ROOT / "data" / "device_transport.sqlite"))).expanduser().resolve()
KEY_FILE = Path(env("JARVIS_DEVICE_SYNC_KEY_FILE", str(DB.parent / "device_transport.key"))).expanduser().resolve()
ALLOWED = {"note", "task", "preference"}
MAX_BYTES = 64 * 1024
MAX_BATCH = 100

def _load_encryption_key() -> bytes:
    """Load/create a local 256-bit key; the key file must be included in protected backups."""
    configured = env("JARVIS_DEVICE_SYNC_KEY", "").strip()
    if configured:
        try:
            key = bytes.fromhex(configured)
        except ValueError as exc:
            raise RuntimeError("JARVIS_DEVICE_SYNC_KEY deve conter 64 caracteres hexadecimais.") from exc
        if len(key) != 32:
            raise RuntimeError("JARVIS_DEVICE_SYNC_KEY deve representar exatamente 32 bytes.")
        return key
    KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(KEY_FILE), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(secrets.token_bytes(32))
            f.flush(); os.fsync(f.fileno())
    except FileExistsError:
        pass
    key = KEY_FILE.read_bytes()
    if len(key) != 32:
        raise RuntimeError("Chave local de sincronização inválida; restaure o backup protegido da chave.")
    try: os.chmod(KEY_FILE, 0o600)
    except OSError: pass
    return key


def _encrypt_event(raw: str) -> str:
    nonce = secrets.token_bytes(12)
    cipher = AESGCM(_load_encryption_key()).encrypt(nonce, raw.encode("utf-8"), b"JARVIS-device-sync-event-v1")
    envelope = {"format": "jarvis-device-event-v1", "nonce": base64.b64encode(nonce).decode(),
                "ciphertext": base64.b64encode(cipher).decode()}
    return json.dumps(envelope, separators=(",", ":"))


def _decrypt_event(stored: str) -> str:
    try:
        envelope = json.loads(stored)
    except Exception:
        return stored  # Legacy plaintext event from pre-6.3 database.
    if not isinstance(envelope, dict) or envelope.get("format") != "jarvis-device-event-v1":
        return stored
    try:
        nonce = base64.b64decode(envelope["nonce"], validate=True)
        ciphertext = base64.b64decode(envelope["ciphertext"], validate=True)
        return AESGCM(_load_encryption_key()).decrypt(nonce, ciphertext, b"JARVIS-device-sync-event-v1").decode("utf-8")
    except Exception as exc:
        raise RuntimeError("Não foi possível descriptografar evento; verifique a chave de sincronização.") from exc

def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=10); c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS sync_events(
      seq INTEGER PRIMARY KEY AUTOINCREMENT, op_id TEXT UNIQUE NOT NULL,
      source_device TEXT NOT NULL, entity_type TEXT NOT NULL, entity_id TEXT NOT NULL,
      base_version INTEGER NOT NULL, payload TEXT NOT NULL, payload_hash TEXT NOT NULL,
      created_at TEXT NOT NULL)""")
    return c

def _safe_payload(payload):
    if not isinstance(payload, dict): raise ValueError("Payload deve ser um objeto.")
    forbidden = {"password", "passwd", "token", "secret", "apikey", "privatekey", "credential", "credentials", "authorization", "cookie", "refresh_token", "access_token"}
    def walk(value):
        if isinstance(value, dict):
            for k, v in value.items():
                normalized = "".join(ch for ch in str(k).lower() if ch.isalnum())
                if normalized in forbidden or normalized.endswith("password") or normalized.endswith("token"):
                    raise ValueError("Credenciais não podem ser sincronizadas.")
                walk(v)
        elif isinstance(value, list):
            for v in value: walk(v)
    walk(payload)
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if len(raw.encode()) > MAX_BYTES: raise ValueError("Payload excede 64 KiB.")
    return raw, hashlib.sha256(raw.encode()).hexdigest()

def push(token: str, operations: list[dict]) -> dict:
    device = device_sync.authenticate_device(token)
    if not device: raise PermissionError("Sessão de dispositivo inválida ou revogada.")
    if not isinstance(operations, list) or not 1 <= len(operations) <= MAX_BATCH:
        raise ValueError("Envie entre 1 e 100 operações por lote.")
    accepted = duplicates = conflicts = 0
    accepted_ids, duplicate_ids, conflict_ids = [], [], []
    with _connect() as c:
        for op in operations:
            try:
                op_id = str(uuid.UUID(op["op_id"]))
                entity_type = op["entity_type"]
                entity_id = op["entity_id"]
                base = int(op.get("base_version", 0))
                if entity_type not in ALLOWED or not isinstance(entity_id, str) or not entity_id or len(entity_id) > 120 or base < 0:
                    raise ValueError()
                raw, _ = _safe_payload(op["payload"])
                identity = json.dumps([entity_type, entity_id, base, raw], ensure_ascii=False, separators=(",", ":"))
                digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()
            except Exception as exc:
                if isinstance(exc, ValueError) and str(exc): raise
                raise ValueError("Operação contém campos inválidos.")
            old = c.execute("SELECT payload_hash,source_device FROM sync_events WHERE op_id=?", (op_id,)).fetchone()
            if old:
                if old["payload_hash"] == digest and old["source_device"] == device["device_id"]:
                    duplicates += 1; duplicate_ids.append(op_id)
                else:
                    conflicts += 1; conflict_ids.append(op_id)
                continue
            latest = c.execute("SELECT base_version FROM sync_events WHERE entity_type=? AND entity_id=? ORDER BY seq DESC LIMIT 1",
                               (entity_type, entity_id)).fetchone()
            expected_base = (int(latest["base_version"]) + 1) if latest else 0
            if base != expected_base:
                conflicts += 1; conflict_ids.append(op_id)
                continue
            c.execute("INSERT INTO sync_events(op_id,source_device,entity_type,entity_id,base_version,payload,payload_hash,created_at) VALUES(?,?,?,?,?,?,?,?)",
                      (op_id, device["device_id"], entity_type, entity_id, base, _encrypt_event(raw), digest, datetime.now(timezone.utc).isoformat()))
            accepted += 1; accepted_ids.append(op_id)
        last = c.execute("SELECT COALESCE(MAX(seq),0) n FROM sync_events").fetchone()["n"]
    return {"accepted": accepted, "duplicates": duplicates, "conflicts": conflicts,
            "accepted_op_ids": accepted_ids, "duplicate_op_ids": duplicate_ids,
            "conflict_op_ids": conflict_ids, "cursor": last,
            "note": "Operações recebidas como eventos; conflitos de versão são retidos para revisão e nada é aplicado automaticamente."}

def pull(token: str, cursor: int = 0, limit: int = 100) -> dict:
    device = device_sync.authenticate_device(token)
    if not device: raise PermissionError("Sessão de dispositivo inválida ou revogada.")
    if cursor < 0: raise ValueError("Cursor inválido.")
    limit = max(1, min(int(limit), MAX_BATCH))
    with _connect() as c:
        rows = c.execute("SELECT * FROM sync_events WHERE seq>? AND source_device<>? ORDER BY seq LIMIT ?",
                         (cursor, device["device_id"], limit)).fetchall()
        events = []
        for r in rows:
            events.append({"cursor": r["seq"], "op_id": r["op_id"], "source_device": r["source_device"],
                           "entity_type": r["entity_type"], "entity_id": r["entity_id"],
                           "base_version": r["base_version"], "payload": json.loads(_decrypt_event(r["payload"])),
                           "payload_sha256": r["payload_hash"], "created_at": r["created_at"]})
        max_cursor = c.execute("SELECT COALESCE(MAX(seq),0) n FROM sync_events").fetchone()["n"]
    next_cursor = events[-1]["cursor"] if events else max_cursor
    return {"events": events, "next_cursor": next_cursor,
            "server_cursor": max_cursor, "has_more": bool(events and next_cursor < max_cursor)}

def status() -> dict:
    with _connect() as c:
        count = c.execute("SELECT COUNT(*) n FROM sync_events").fetchone()["n"]
        cursor = c.execute("SELECT COALESCE(MAX(seq),0) n FROM sync_events").fetchone()["n"]
    return {"transport": "authenticated_incremental", "events": count, "cursor": cursor,
            "event_encryption_at_rest": True, "automatic_apply": False, "network_ports_opened": False}
