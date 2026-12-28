"""JARVIS 7.47: durable task monitoring, checkpoints and interruption recovery.

This layer records orchestration state only. It never dispatches shell commands or
external agents; every resumed execution returns to an approval-required state.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone, timedelta
from .database import connect, audit

VERSION = "7.47.0"
TASK_STATES = {"proposed", "approved", "in_progress", "blocked", "review", "done", "cancelled"}

def _now():
    return datetime.now(timezone.utc).isoformat()

def init_v747():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS orchestration_checkpoints_v747(
            id TEXT PRIMARY KEY, task_id TEXT NOT NULL, sequence INTEGER NOT NULL,
            state TEXT NOT NULL, payload_json TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(task_id, sequence))""")
        c.execute("""CREATE INDEX IF NOT EXISTS idx_orchestration_checkpoints_task
            ON orchestration_checkpoints_v747(task_id, sequence)""")
        c.execute("""CREATE TABLE IF NOT EXISTS orchestration_monitor_v747(
            task_id TEXT PRIMARY KEY, last_seen_at TEXT NOT NULL,
            heartbeat_count INTEGER NOT NULL DEFAULT 0, recovery_count INTEGER NOT NULL DEFAULT 0,
            last_event TEXT NOT NULL DEFAULT '')""")

def checkpoint_task(task_id: str, payload: dict | None = None, label: str = "checkpoint"):
    if not isinstance(payload or {}, dict):
        raise ValueError("O checkpoint deve ser um objeto JSON.")
    init_v747()
    now = _now()
    with connect() as c:
        task = c.execute("SELECT status FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone()
        if not task: raise KeyError("Tarefa não encontrada.")
        seq = c.execute("SELECT COALESCE(MAX(sequence),0)+1 AS n FROM orchestration_checkpoints_v747 WHERE task_id=?", (task_id,)).fetchone()["n"]
        import uuid
        cid = "ckpt-" + uuid.uuid4().hex[:12]
        snapshot = {"label": str(label)[:80], "task_status": task["status"], "payload": payload or {}}
        c.execute("INSERT INTO orchestration_checkpoints_v747 VALUES(?,?,?,?,?,?)",
                  (cid, task_id, seq, task["status"], json.dumps(snapshot, ensure_ascii=False), now))
        c.execute("""INSERT INTO orchestration_monitor_v747(task_id,last_seen_at,heartbeat_count,last_event)
                     VALUES(?,?,1,'checkpoint') ON CONFLICT(task_id) DO UPDATE SET
                     last_seen_at=excluded.last_seen_at, heartbeat_count=orchestration_monitor_v747.heartbeat_count+1,
                     last_event='checkpoint'""", (task_id, now))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",
                  (task_id, "checkpoint_created", json.dumps({"checkpoint_id":cid,"sequence":seq,"label":label}), now))
    audit("orchestration_checkpoint", f"{task_id}:{cid}")
    return {"id":cid,"task_id":task_id,"sequence":seq,"state":task["status"],"created_at":now}

def latest_checkpoint(task_id: str):
    init_v747()
    with connect() as c:
        row = c.execute("SELECT * FROM orchestration_checkpoints_v747 WHERE task_id=? ORDER BY sequence DESC LIMIT 1", (task_id,)).fetchone()
    if not row: return None
    item = dict(row); item["payload"] = json.loads(item.pop("payload_json"))
    return item

def heartbeat(task_id: str, event: str = "heartbeat"):
    init_v747()
    now = _now()
    with connect() as c:
        if not c.execute("SELECT 1 FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone():
            return None
        c.execute("""INSERT INTO orchestration_monitor_v747(task_id,last_seen_at,heartbeat_count,last_event)
                     VALUES(?,?,1,?) ON CONFLICT(task_id) DO UPDATE SET
                     last_seen_at=excluded.last_seen_at,
                     heartbeat_count=orchestration_monitor_v747.heartbeat_count+1,
                     last_event=excluded.last_event""", (task_id,now,str(event)[:80]))
    return {"task_id":task_id,"last_seen_at":now,"event":event}

def monitor_tasks(stale_after_seconds: int = 900):
    init_v747()
    cutoff = (datetime.now(timezone.utc)-timedelta(seconds=max(1,int(stale_after_seconds)))).isoformat()
    with connect() as c:
        rows = c.execute("""SELECT t.id,t.title,t.status,t.updated_at,m.last_seen_at,m.heartbeat_count,
                            m.recovery_count,m.last_event
                            FROM orchestration_tasks t LEFT JOIN orchestration_monitor_v747 m ON m.task_id=t.id
                            ORDER BY t.updated_at DESC""").fetchall()
    monitored=[]
    for row in rows:
        d=dict(row)
        reference=d.get("last_seen_at") or d["updated_at"]
        d["stale"] = d["status"] in {"approved","in_progress","review","blocked"} and reference < cutoff
        d["monitor_state"] = "stale" if d["stale"] else "active" if d["status"] in {"approved","in_progress","review"} else d["status"]
        monitored.append(d)
    return {"checked_at":_now(),"stale_after_seconds":stale_after_seconds,"tasks":monitored,
            "stale_count":sum(1 for x in monitored if x["stale"])}

def recover_interrupted_task(task_id: str):
    """Restore the latest checkpoint and pause for human review; never auto-resume."""
    init_v747()
    snap=latest_checkpoint(task_id)
    if not snap: raise ValueError("Não existe checkpoint para recuperar.")
    now=_now()
    with connect() as c:
        row=c.execute("SELECT status FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone()
        if not row: raise KeyError("Tarefa não encontrada.")
        if row["status"] in {"done","cancelled"}:
            raise ValueError("Tarefas concluídas/canceladas não podem ser recuperadas.")
        # Recovery is intentionally conservative: the restored task remains blocked.
        c.execute("UPDATE orchestration_tasks SET status='blocked',approval_required=1,updated_at=? WHERE id=?",(now,task_id))
        c.execute("""UPDATE orchestration_monitor_v747 SET last_seen_at=?,recovery_count=recovery_count+1,
                     last_event='recovered_requires_approval' WHERE task_id=?""",(now,task_id))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",
                  (task_id,"task_recovered",json.dumps({"checkpoint_id":snap["id"],"requires_human_approval":True}),now))
    audit("orchestration_task_recovered", f"{task_id}:{snap['id']}")
    return {"task_id":task_id,"status":"blocked","approval_required":True,
            "checkpoint":snap,"execution_resumed":False,"message":"Estado recuperado; revise e aprove antes de continuar."}

def task_timeline(task_id: str, limit: int = 100):
    with connect() as c:
        rows=c.execute("SELECT event,details,created_at FROM orchestration_events WHERE task_id=? ORDER BY id DESC LIMIT ?",
                       (task_id,max(1,min(int(limit),300)))).fetchall()
    return [dict(r) for r in reversed(rows)]
