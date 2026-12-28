"""Durable human-consent workflow for external and consequential actions."""
from __future__ import annotations
import json, sqlite3, uuid
from datetime import datetime, timezone
from pathlib import Path
from .config import DB_PATH

DB = Path(DB_PATH).with_name("jarvis_consents.sqlite3")

# Categories that must never be executed autonomously.
POLICY = {
    "cloud_compute": {"risk":"cost_and_external_compute","approval":"per_action","execution":"adapter_required"},
    "publish_content": {"risk":"public_external_publication","approval":"per_action","execution":"adapter_required"},
    "network_change": {"risk":"connectivity_and_device_settings","approval":"per_action","execution":"local_adapter_required"},
    "vpn_access": {"risk":"remote_network_access_and_device_identity","approval":"per_action","execution":"validated_platform_adapter_required"},
    "agent_task": {"risk":"code_or_filesystem_modification","approval":"per_action","execution":"sandbox_required"},
    "media_generation": {"risk":"external_service_or_credits","approval":"per_action_if_paid","execution":"provider_adapter_required"},
    "motion_capture": {"risk":"personal_biometric_data","approval":"explicit_subject_consent","execution":"local_adapter_required"},
    "legal_research": {"risk":"high_impact_information","approval":"professional_review","execution":"read_only_only"},
    "reverse_engineering": {"risk":"software_analysis","approval":"ownership_or_written_authorization","execution":"read_only_authorized_targets"},
}
VALID_CATEGORIES=set(POLICY)
VALID_STATUSES={"pending","approved","rejected","expired","consumed"}

def _conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c=sqlite3.connect(DB)
    c.row_factory=sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS action_consents(
      id TEXT PRIMARY KEY, category TEXT NOT NULL, action TEXT NOT NULL,
      summary TEXT NOT NULL, target TEXT NOT NULL, requested_by TEXT NOT NULL,
      status TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL,
      decided_at TEXT, decision_note TEXT, payload_json TEXT NOT NULL)""")
    c.commit()
    return c

def create_request(category:str, action:str, summary:str, target:str="", requested_by:str="user", payload:dict|None=None, ttl_minutes:int=30):
    if category not in VALID_CATEGORIES: raise ValueError("Categoria de ação não reconhecida.")
    if not action or len(action)>80 or not summary or len(summary)>1000 or len(target)>300: raise ValueError("Dados da solicitação inválidos.")
    if ttl_minutes<1 or ttl_minutes>1440: raise ValueError("Validade deve ficar entre 1 e 1440 minutos.")
    now=datetime.now(timezone.utc)
    item={"id":str(uuid.uuid4()),"category":category,"action":action,"summary":summary,
          "target":target,"requested_by":requested_by[:80],"status":"pending",
          "created_at":now.isoformat(),"expires_at":(now.timestamp()+ttl_minutes*60),
          "payload_json":json.dumps(payload or {},ensure_ascii=False)}
    with _conn() as c:
        c.execute("INSERT INTO action_consents VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
          (item["id"],item["category"],item["action"],item["summary"],item["target"],
           item["requested_by"],item["status"],item["created_at"],
           datetime.fromtimestamp(item["expires_at"],timezone.utc).isoformat(),
           None,None,item["payload_json"]))
    item.pop("payload_json")
    item["policy"]=POLICY[category]
    return item

def _public(row):
    d=dict(row); d["payload"]=json.loads(d.pop("payload_json"))
    d["policy"]=POLICY[d["category"]]
    return d

def list_requests(status:str|None=None, limit:int=100):
    if status and status not in VALID_STATUSES: raise ValueError("Status inválido.")
    with _conn() as c:
        if status: rows=c.execute("SELECT * FROM action_consents WHERE status=? ORDER BY created_at DESC LIMIT ?",(status,min(limit,250))).fetchall()
        else: rows=c.execute("SELECT * FROM action_consents ORDER BY created_at DESC LIMIT ?",(min(limit,250),)).fetchall()
    return [_public(r) for r in rows]

def decide(request_id:str, approve:bool, note:str=""):
    with _conn() as c:
        row=c.execute("SELECT * FROM action_consents WHERE id=?",(request_id,)).fetchone()
        if not row: raise KeyError("Solicitação não encontrada.")
        if row["status"]!="pending": raise ValueError("A solicitação já foi decidida ou não está pendente.")
        expiry=datetime.fromisoformat(row["expires_at"])
        if expiry.timestamp()<datetime.now(timezone.utc).timestamp():
            c.execute("UPDATE action_consents SET status='expired' WHERE id=?",(request_id,))
            raise ValueError("A solicitação expirou; crie uma nova.")
        status="approved" if approve else "rejected"
        c.execute("UPDATE action_consents SET status=?,decided_at=?,decision_note=? WHERE id=?",
          (status,datetime.now(timezone.utc).isoformat(),note[:1000],request_id))
        updated=c.execute("SELECT * FROM action_consents WHERE id=?",(request_id,)).fetchone()
    return _public(updated)

def authorize_execution(request_id:str, category:str):
    """Gate only: returns authorization metadata; does not execute the requested action."""
    with _conn() as c:
        row=c.execute("SELECT * FROM action_consents WHERE id=?",(request_id,)).fetchone()
        if not row: raise KeyError("Solicitação não encontrada.")
        if row["category"]!=category: raise ValueError("A categoria não corresponde à autorização.")
        if row["status"]!="approved": raise PermissionError("É necessária aprovação humana válida.")
        expiry=datetime.fromisoformat(row["expires_at"])
        if expiry.timestamp()<datetime.now(timezone.utc).timestamp():
            c.execute("UPDATE action_consents SET status='expired' WHERE id=?",(request_id,))
            raise PermissionError("A autorização expirou.")
        return {"authorized":True,"request_id":request_id,"category":category,
                "execution":"not_performed","message":"Aprovação registrada. A execução ainda exige adaptador específico e nova chamada explícita."}
