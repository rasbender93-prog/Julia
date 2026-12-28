"""Protocolos e triagem auditável para revisões de literatura (JARVIS 4.5)."""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from ..database import connect

DECISIONS = {"include", "exclude", "maybe"}

def _now(): return datetime.now(timezone.utc).isoformat()

def ensure_tables():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS review_protocols(
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL, title TEXT NOT NULL,
            question TEXT NOT NULL, inclusion_criteria TEXT NOT NULL,
            exclusion_criteria TEXT NOT NULL, databases TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS review_screenings(
            id INTEGER PRIMARY KEY AUTOINCREMENT, protocol_id TEXT NOT NULL,
            record_id TEXT NOT NULL, decision TEXT NOT NULL, reason TEXT NOT NULL,
            reviewer TEXT NOT NULL, stage TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(protocol_id,record_id,stage))""")

def create_protocol(project_id, title, question, inclusion_criteria, exclusion_criteria, databases):
    ensure_tables()
    with connect() as db:
        if not db.execute("SELECT 1 FROM academic_projects WHERE id=?", (project_id,)).fetchone():
            raise KeyError("Projeto acadêmico não encontrado.")
        pid, now = str(uuid.uuid4()), _now()
        db.execute("INSERT INTO review_protocols VALUES(?,?,?,?,?,?,?,?,?,?)",
            (pid, project_id, title, question, json.dumps(inclusion_criteria,ensure_ascii=False),
             json.dumps(exclusion_criteria,ensure_ascii=False), json.dumps(databases,ensure_ascii=False), "active", now, now))
    return get_protocol(pid)

def get_protocol(protocol_id):
    ensure_tables()
    with connect() as db:
        r=db.execute("SELECT * FROM review_protocols WHERE id=?",(protocol_id,)).fetchone()
        if not r: return None
        counts=db.execute("SELECT stage,decision,COUNT(*) n FROM review_screenings WHERE protocol_id=? GROUP BY stage,decision",(protocol_id,)).fetchall()
        total=db.execute("SELECT COUNT(DISTINCT record_id) n FROM research_project_records WHERE project_id=?",(r['project_id'],)).fetchone()['n']
        screening=db.execute("SELECT COUNT(DISTINCT record_id) n FROM review_screenings WHERE protocol_id=? AND stage='title_abstract'",(protocol_id,)).fetchone()['n']
        full=db.execute("SELECT COUNT(DISTINCT record_id) n FROM review_screenings WHERE protocol_id=? AND stage='full_text'",(protocol_id,)).fetchone()['n']
    flow={"records_in_project_library":total,"screened_title_abstract":screening,"assessed_full_text":full,"included":0,"excluded_title_abstract":0,"excluded_full_text":0,"awaiting_decision":max(0,total-screening)}
    for x in counts:
        if x['stage']=='title_abstract' and x['decision']=='exclude': flow['excluded_title_abstract']=x['n']
        if x['stage']=='full_text' and x['decision']=='exclude': flow['excluded_full_text']=x['n']
        if x['stage']=='full_text' and x['decision']=='include': flow['included']=x['n']
    return {"id":r['id'],"project_id":r['project_id'],"title":r['title'],"question":r['question'],
      "inclusion_criteria":json.loads(r['inclusion_criteria']),"exclusion_criteria":json.loads(r['exclusion_criteria']),
      "databases":json.loads(r['databases']),"status":r['status'],"created_at":r['created_at'],"flow":flow,
      "flow_note":"Contagens calculadas a partir dos registros vinculados ao projeto e das decisões registradas; não equivalem a uma declaração PRISMA validada."}

def list_protocols(project_id):
    ensure_tables()
    with connect() as db: ids=[r['id'] for r in db.execute("SELECT id FROM review_protocols WHERE project_id=? ORDER BY created_at DESC",(project_id,)).fetchall()]
    return [get_protocol(x) for x in ids]

def record_screening(protocol_id, record_id, decision, reason, reviewer='human-reviewer', stage='title_abstract'):
    ensure_tables()
    if decision not in DECISIONS: raise ValueError('Decisão deve ser include, exclude ou maybe.')
    if stage not in {'title_abstract','full_text'}: raise ValueError('Etapa inválida.')
    with connect() as db:
        p=db.execute("SELECT project_id FROM review_protocols WHERE id=?",(protocol_id,)).fetchone()
        if not p: raise KeyError('Protocolo não encontrado.')
        if not db.execute("SELECT 1 FROM research_project_records WHERE project_id=? AND record_id=?",(p['project_id'],record_id)).fetchone():
            raise ValueError('A referência precisa estar vinculada ao projeto antes da triagem.')
        db.execute("INSERT INTO review_screenings(protocol_id,record_id,decision,reason,reviewer,stage,created_at) VALUES(?,?,?,?,?,?,?) ON CONFLICT(protocol_id,record_id,stage) DO UPDATE SET decision=excluded.decision,reason=excluded.reason,reviewer=excluded.reviewer,created_at=excluded.created_at",
          (protocol_id,record_id,decision,reason[:3000],reviewer[:120],stage,_now()))
    return get_protocol(protocol_id)

def list_screenings(protocol_id):
    ensure_tables()
    with connect() as db:
        rows=db.execute("SELECT s.*,r.title,r.doi FROM review_screenings s JOIN research_records r ON r.id=s.record_id WHERE protocol_id=? ORDER BY s.created_at",(protocol_id,)).fetchall()
    return [dict(x) for x in rows]


# 4.6: independent dual screening and adjudication.
def ensure_dual_tables():
    ensure_tables()
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS review_votes(
            id INTEGER PRIMARY KEY AUTOINCREMENT, protocol_id TEXT NOT NULL,
            record_id TEXT NOT NULL, stage TEXT NOT NULL, reviewer TEXT NOT NULL,
            decision TEXT NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(protocol_id,record_id,stage,reviewer))""")
        db.execute("""CREATE TABLE IF NOT EXISTS review_adjudications(
            protocol_id TEXT NOT NULL, record_id TEXT NOT NULL, stage TEXT NOT NULL,
            decision TEXT NOT NULL, reason TEXT NOT NULL, adjudicator TEXT NOT NULL,
            created_at TEXT NOT NULL, PRIMARY KEY(protocol_id,record_id,stage))""")

def cast_independent_vote(protocol_id, record_id, stage, reviewer, decision, reason=""):
    ensure_dual_tables()
    if decision not in DECISIONS: raise ValueError("Decisão deve ser include, exclude ou maybe.")
    if stage not in {"title_abstract","full_text"}: raise ValueError("Etapa inválida.")
    reviewer=(reviewer or "").strip()
    if len(reviewer)<2: raise ValueError("Identifique cada revisor com pelo menos 2 caracteres.")
    with connect() as db:
        p=db.execute("SELECT project_id FROM review_protocols WHERE id=?",(protocol_id,)).fetchone()
        if not p: raise KeyError("Protocolo não encontrado.")
        if not db.execute("SELECT 1 FROM research_project_records WHERE project_id=? AND record_id=?",(p["project_id"],record_id)).fetchone():
            raise ValueError("A referência precisa estar vinculada ao projeto.")
        db.execute("""INSERT INTO review_votes(protocol_id,record_id,stage,reviewer,decision,reason,created_at)
          VALUES(?,?,?,?,?,?,?) ON CONFLICT(protocol_id,record_id,stage,reviewer)
          DO UPDATE SET decision=excluded.decision,reason=excluded.reason,created_at=excluded.created_at""",
          (protocol_id,record_id,stage,reviewer,decision,reason[:3000],_now()))
    return vote_status(protocol_id,record_id,stage)

def vote_status(protocol_id, record_id, stage):
    ensure_dual_tables()
    with connect() as db:
        rows=db.execute("SELECT reviewer,decision,reason,created_at FROM review_votes WHERE protocol_id=? AND record_id=? AND stage=? ORDER BY reviewer",(protocol_id,record_id,stage)).fetchall()
        adjud=db.execute("SELECT decision,reason,adjudicator,created_at FROM review_adjudications WHERE protocol_id=? AND record_id=? AND stage=?",(protocol_id,record_id,stage)).fetchone()
    votes=[dict(x) for x in rows]
    decisions={x["decision"] for x in votes}
    return {"protocol_id":protocol_id,"record_id":record_id,"stage":stage,"votes":votes,
      "reviewers_count":len(votes),"status":"adjudicated" if adjud else ("agreement" if len(votes)>=2 and len(decisions)==1 else "disagreement" if len(votes)>=2 else "awaiting_second_reviewer"),
      "adjudication":dict(adjud) if adjud else None}

def adjudicate(protocol_id, record_id, stage, decision, reason, adjudicator):
    ensure_dual_tables()
    if decision not in DECISIONS: raise ValueError("Decisão inválida.")
    if len((adjudicator or "").strip())<2: raise ValueError("Identifique o adjudicador.")
    state=vote_status(protocol_id,record_id,stage)
    if state["reviewers_count"]<2: raise ValueError("São necessárias duas avaliações independentes antes da adjudicação.")
    with connect() as db:
        db.execute("""INSERT INTO review_adjudications VALUES(?,?,?,?,?,?,?)
          ON CONFLICT(protocol_id,record_id,stage) DO UPDATE SET decision=excluded.decision,
          reason=excluded.reason,adjudicator=excluded.adjudicator,created_at=excluded.created_at""",
          (protocol_id,record_id,stage,decision,reason[:3000],adjudicator,_now()))
        db.execute("""INSERT INTO review_screenings(protocol_id,record_id,decision,reason,reviewer,stage,created_at)
          VALUES(?,?,?,?,?,?,?) ON CONFLICT(protocol_id,record_id,stage) DO UPDATE SET decision=excluded.decision,
          reason=excluded.reason,reviewer=excluded.reviewer,created_at=excluded.created_at""",
          (protocol_id,record_id,decision,"Adjudicação: "+reason,adjudicator,stage,_now()))
    return vote_status(protocol_id,record_id,stage)

def list_vote_statuses(protocol_id):
    ensure_dual_tables()
    with connect() as db:
        pairs=db.execute("SELECT DISTINCT record_id,stage FROM review_votes WHERE protocol_id=?",(protocol_id,)).fetchall()
    return [vote_status(protocol_id,x["record_id"],x["stage"]) for x in pairs]
