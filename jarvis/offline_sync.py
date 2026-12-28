"""Local-first append-only sync ledger. No network transport or secrets are handled here."""
from __future__ import annotations
import hashlib, json, os, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
from .config import ROOT, env

DB = Path(env("JARVIS_SYNC_DB", str(ROOT / "data" / "sync_ledger.sqlite"))).expanduser().resolve()
DEVICE_FILE = Path(env("JARVIS_DEVICE_ID_FILE", str(ROOT / "data" / "device_id"))).expanduser().resolve()
ALLOWED_TYPES = {"note", "task", "preference"}
MAX_PAYLOAD = 64 * 1024

def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("""CREATE TABLE IF NOT EXISTS operations(
      op_id TEXT PRIMARY KEY, device_id TEXT NOT NULL, entity_type TEXT NOT NULL,
      entity_id TEXT NOT NULL, base_version INTEGER NOT NULL, payload TEXT NOT NULL,
      payload_sha256 TEXT NOT NULL, created_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending')""")
    return c

def device_id() -> str:
    DEVICE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if DEVICE_FILE.exists():
        value = DEVICE_FILE.read_text(encoding="utf-8").strip()
        try: return str(uuid.UUID(value))
        except ValueError: pass
    value = str(uuid.uuid4())
    fd = os.open(DEVICE_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(value)
    return value

def enqueue(entity_type: str, entity_id: str, payload: dict, base_version: int = 0) -> dict:
    if entity_type not in ALLOWED_TYPES: raise ValueError("Tipo de entidade não permitido.")
    if not entity_id or len(entity_id) > 120: raise ValueError("Identificador de entidade inválido.")
    if base_version < 0: raise ValueError("Versão-base inválida.")
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if len(raw.encode()) > MAX_PAYLOAD: raise ValueError("Payload excede 64 KiB.")
    forbidden = {"password", "token", "secret", "api_key", "private_key", "credential"}
    if any(k.lower() in forbidden for k in payload): raise ValueError("Credenciais não podem ser sincronizadas.")
    oid = str(uuid.uuid4()); digest = hashlib.sha256(raw.encode()).hexdigest()
    now = datetime.now(timezone.utc).isoformat()
    with _connect() as c:
        c.execute("INSERT INTO operations VALUES(?,?,?,?,?,?,?,?, 'pending')",
                  (oid, device_id(), entity_type, entity_id, base_version, raw, digest, now))
    return {"op_id": oid, "device_id": device_id(), "entity_type": entity_type,
            "entity_id": entity_id, "base_version": base_version, "created_at": now,
            "status": "pending", "payload_sha256": digest}

def status() -> dict:
    with _connect() as c:
        rows = c.execute("SELECT status,COUNT(*) n FROM operations GROUP BY status").fetchall()
    counts = {r["status"]: r["n"] for r in rows}
    return {"device_id": device_id(), "pending": counts.get("pending", 0),
            "conflicts": counts.get("conflict", 0), "applied": counts.get("applied", 0),
            "transport": "manual_bundle_only", "network_sync_enabled": False}

def export_bundle(limit: int = 500) -> dict:
    with _connect() as c:
        rows = c.execute("SELECT * FROM operations WHERE status IN ('pending','conflict') ORDER BY created_at LIMIT ?", (max(1,min(limit,500)),)).fetchall()
    ops = []
    for r in rows:
        x = dict(r); x["payload"] = json.loads(x["payload"]); ops.append(x)
    bundle = {"format": "jarvis-sync-v1", "exported_at": datetime.now(timezone.utc).isoformat(),
              "source_device": device_id(), "operations": ops}
    canonical = json.dumps(bundle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    bundle["bundle_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return bundle

def import_bundle(bundle: dict) -> dict:
    if not isinstance(bundle, dict) or bundle.get("format") != "jarvis-sync-v1": raise ValueError("Formato de pacote inválido.")
    ops = bundle.get("operations")
    if not isinstance(ops, list) or len(ops) > 500: raise ValueError("Lista de operações inválida ou excessiva.")
    accepted = duplicates = conflicts = 0
    with _connect() as c:
        for op in ops:
            try:
                oid = str(uuid.UUID(op["op_id"])); et = op["entity_type"]; eid = op["entity_id"]
                payload = op["payload"]; base = int(op["base_version"]); source = str(uuid.UUID(op["device_id"]))
                if et not in ALLOWED_TYPES or not isinstance(payload, dict) or base < 0 or len(eid) > 120: raise ValueError()
                raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                if len(raw.encode()) > MAX_PAYLOAD or any(k.lower() in {"password","token","secret","api_key","private_key","credential"} for k in payload): raise ValueError()
                digest = hashlib.sha256(raw.encode()).hexdigest()
            except Exception: raise ValueError("Operação contém campos inválidos ou dados não permitidos.")
            old = c.execute("SELECT payload_sha256 FROM operations WHERE op_id=?", (oid,)).fetchone()
            if old:
                if old["payload_sha256"] == digest: duplicates += 1
                else: conflicts += 1
                continue
            c.execute("INSERT INTO operations VALUES(?,?,?,?,?,?,?,?, 'pending')",
                      (oid, source, et, eid, base, raw, digest, op.get("created_at") or datetime.now(timezone.utc).isoformat()))
            accepted += 1
    return {"accepted": accepted, "duplicates": duplicates, "conflicts": conflicts,
            "note": "Importação adiciona operações à fila; não aplica alterações automaticamente."}
