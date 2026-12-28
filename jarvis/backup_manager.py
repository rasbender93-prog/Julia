"""Verified local SQLite snapshots with explicit, reversible restore."""
from __future__ import annotations
import argparse, hashlib, json, os, re, sqlite3, tempfile, zipfile
from datetime import datetime, timezone
from pathlib import Path
from .config import DB_PATH, ROOT, env

BACKUP_DIR = Path(env("JARVIS_BACKUP_DIR", str(ROOT / "backups"))).expanduser().resolve()
_ID = re.compile(r"^jarvis-db-[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}\.zip$")

def _db_path() -> Path:
    return Path(DB_PATH).expanduser().resolve()

def _sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024), b""): h.update(chunk)
    return h.hexdigest()

def create_backup(reason: str="manual") -> dict:
    source=_db_path()
    if not source.is_file(): raise FileNotFoundError("Banco JARVIS não encontrado.")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name=f"jarvis-db-{stamp}-{os.urandom(4).hex()}.zip"
    with tempfile.TemporaryDirectory(prefix="jarvis-backup-") as td:
        snapshot=Path(td)/"database.sqlite"
        src=sqlite3.connect(str(source))
        try:
            dst=sqlite3.connect(str(snapshot))
            try: src.backup(dst)
            finally: dst.close()
        finally: src.close()
        check=sqlite3.connect(str(snapshot))
        try:
            integrity=check.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok": raise RuntimeError("Snapshot SQLite não passou na verificação de integridade.")
        finally: check.close()
        manifest={"format":1,"created_at":datetime.now(timezone.utc).isoformat(),"reason":reason[:120],"database_sha256":_sha(snapshot),"database_bytes":snapshot.stat().st_size,"contents":["database.sqlite"],"secrets_excluded":True}
        archive=BACKUP_DIR/name
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            z.write(snapshot,"database.sqlite")
            z.writestr("manifest.json",json.dumps(manifest,indent=2))
    return {"id":name,"created_at":manifest["created_at"],"bytes":archive.stat().st_size,"sha256":_sha(archive),"verified":True,"reason":reason[:120]}

def list_backups(limit:int=30) -> list[dict]:
    if not BACKUP_DIR.exists(): return []
    rows=[]
    for p in sorted(BACKUP_DIR.glob("jarvis-db-*.zip"),key=lambda x:x.stat().st_mtime,reverse=True)[:max(1,min(limit,100))]:
        if not _ID.fullmatch(p.name): continue
        try:
            with zipfile.ZipFile(p) as z:
                m=json.loads(z.read("manifest.json"))
            rows.append({"id":p.name,"created_at":m.get("created_at"),"bytes":p.stat().st_size,"sha256":_sha(p),"verified":_verify_archive(p)})
        except Exception: rows.append({"id":p.name,"bytes":p.stat().st_size,"verified":False})
    return rows

def _verify_archive(path:Path) -> bool:
    try:
        with zipfile.ZipFile(path) as z:
            if set(z.namelist()) != {"database.sqlite","manifest.json"}: return False
            m=json.loads(z.read("manifest.json"))
            data=z.read("database.sqlite")
            if hashlib.sha256(data).hexdigest()!=m.get("database_sha256"): return False
            with tempfile.NamedTemporaryFile(suffix=".sqlite") as f:
                f.write(data); f.flush()
                c=sqlite3.connect(f.name)
                try: return c.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
                finally: c.close()
    except Exception: return False

def verify_backup(backup_id: str) -> dict:
    """Verify one allowlisted local archive without extracting it to disk."""
    if not isinstance(backup_id, str) or not _ID.fullmatch(backup_id):
        raise ValueError("Identificador de backup inválido.")
    archive = (BACKUP_DIR / backup_id).resolve()
    if BACKUP_DIR not in archive.parents or not archive.is_file():
        raise FileNotFoundError("Backup não encontrado.")
    verified = _verify_archive(archive)
    return {"id": backup_id, "verified": verified,
            "sha256": _sha(archive), "bytes": archive.stat().st_size,
            "note": "Verificação não restaura nem modifica o banco ativo."}


def restore_backup(backup_id:str, confirmed:bool=False) -> dict:
    if not confirmed: raise PermissionError("Restauração exige confirmação explícita.")
    if not _ID.fullmatch(backup_id): raise ValueError("Identificador de backup inválido.")
    archive=(BACKUP_DIR/backup_id).resolve()
    if BACKUP_DIR not in archive.parents or not archive.is_file(): raise FileNotFoundError("Backup não encontrado.")
    if not _verify_archive(archive): raise ValueError("Backup corrompido ou manifesto inválido.")
    # A snapshot atual é preservada antes de substituir o banco.
    safety=create_backup("pre-restore safety snapshot")
    target=_db_path(); target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(prefix="jarvis-restore-") as td:
        snapshot=Path(td)/"snapshot.sqlite"
        snapshot.write_bytes(z.read("database.sqlite"))
        temp_target=Path(td)/"restored.sqlite"
        src=sqlite3.connect(str(snapshot)); dst=sqlite3.connect(str(temp_target))
        try: src.backup(dst)
        finally: dst.close(); src.close()
        chk=sqlite3.connect(str(temp_target))
        try:
            if chk.execute("PRAGMA integrity_check").fetchone()[0] != "ok": raise RuntimeError("Banco restaurado não passou na integridade.")
        finally: chk.close()
        # Replace only after validation. The server should be stopped for a production restore.
        os.replace(temp_target,target)
    for suffix in ("-wal","-shm"):
        side=Path(str(target)+suffix)
        if side.exists(): side.unlink()
    return {"restored":backup_id,"safety_backup":safety["id"],"verified":True,"warning":"Para restauração em produção, pare o servidor antes da operação e reinicie-o depois."}


def main():
    parser=argparse.ArgumentParser(description="JARVIS offline backup utility")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("list",help="List local snapshots")
    sub.add_parser("create",help="Create a verified SQLite snapshot")
    restore=sub.add_parser("restore",help="Restore a snapshot; stop JARVIS server first")
    restore.add_argument("backup_id")
    restore.add_argument("--confirm",action="store_true",help="Confirm destructive database replacement")
    args=parser.parse_args()
    if args.command=="list": print(json.dumps(list_backups(),indent=2,ensure_ascii=False))
    elif args.command=="create": print(json.dumps(create_backup("offline CLI"),indent=2,ensure_ascii=False))
    elif args.command=="restore": print(json.dumps(restore_backup(args.backup_id,args.confirm),indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
