"""JARVIS 7.20: project evidence registry and claim-to-source traceability."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse
from .database import connect

PROJECT_STATES={"planning","collecting_evidence","analysis","review","completed","paused"}
ITEM_TYPES={"publication","dataset","database_record","review","analysis","guideline","other"}
EVIDENCE_LEVELS={"not_assessed","database_metadata","preprint","case_or_single_study","observational_study","experimental_study","systematic_review","guideline"}
CONFIDENCE={"not_assessed","low","moderate","high","contested"}
AREAS={"genomics","transcriptomics","proteomics","bioinformatics","biopolymer_genomics","materials_science","genetics","other"}

def _now(): return datetime.now(timezone.utc).isoformat()
def init_v720():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS evidence_projects_v720(
   id TEXT PRIMARY KEY,title TEXT NOT NULL,question TEXT NOT NULL,
   research_area TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS evidence_items_v720(
   id TEXT PRIMARY KEY,project_id TEXT NOT NULL,item_type TEXT NOT NULL,
   title TEXT NOT NULL,source_url TEXT NOT NULL,identifier TEXT NOT NULL,
   evidence_level TEXT NOT NULL,summary TEXT NOT NULL,limitations TEXT NOT NULL,
   created_at TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS evidence_claims_v720(
   id TEXT PRIMARY KEY,project_id TEXT NOT NULL,claim TEXT NOT NULL,
   evidence_item_ids TEXT NOT NULL,confidence TEXT NOT NULL,
   rationale TEXT NOT NULL,created_at TEXT NOT NULL)""")
def status():
 return {"module":"JARVIS 7.20 Research Evidence Management","available":True,
  "project_registry":True,"source_registry":True,"claim_traceability":True,
  "automated_truth_assessment":False,"automatic_causal_inference":False,
  "scope":"human-reviewed research records and claim-to-source traceability"}
def create_project(d):
 title=str(d.get("title","")).strip(); question=str(d.get("question","")).strip()
 area=str(d.get("research_area","")).strip(); state=str(d.get("status","planning")).strip()
 if not 3<=len(title)<=180: raise ValueError("Título inválido.")
 if not 10<=len(question)<=1500: raise ValueError("Pergunta de pesquisa inválida.")
 if area not in AREAS: raise ValueError("Área de pesquisa inválida.")
 if state not in PROJECT_STATES: raise ValueError("Estado do projeto inválido.")
 pid=str(uuid.uuid4()); now=_now()
 with connect() as c:
  c.execute("INSERT INTO evidence_projects_v720 VALUES (?,?,?,?,?,?)",(pid,title,question,area,state,now))
 return {"id":pid,"title":title,"question":question,"research_area":area,"status":state,"created_at":now}
def list_projects(limit=50):
 limit=max(1,min(int(limit),200))
 with connect() as c: rows=c.execute("SELECT * FROM evidence_projects_v720 ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
 return [dict(r) for r in rows]
def _project_exists(pid):
 with connect() as c: return c.execute("SELECT id FROM evidence_projects_v720 WHERE id=?",(pid,)).fetchone() is not None
def add_evidence(d):
 pid=str(d.get("project_id","")).strip()
 if not _project_exists(pid): raise ValueError("Projeto não encontrado.")
 typ=str(d.get("item_type","")).strip(); level=str(d.get("evidence_level","not_assessed")).strip()
 title=str(d.get("title","")).strip(); url=str(d.get("source_url","")).strip()
 parsed=urlparse(url)
 if typ not in ITEM_TYPES: raise ValueError("Tipo de evidência inválido.")
 if level not in EVIDENCE_LEVELS: raise ValueError("Nível de evidência inválido.")
 if not 3<=len(title)<=250: raise ValueError("Título inválido.")
 if parsed.scheme!="https" or not parsed.netloc: raise ValueError("Informe uma URL HTTPS pública.")
 identifier=str(d.get("identifier","")).strip()
 summary=str(d.get("summary","")).strip(); limitations=str(d.get("limitations","")).strip()
 if not 5<=len(summary)<=3000: raise ValueError("Síntese inválida.")
 if len(identifier)>200 or len(limitations)>2000: raise ValueError("Campo extenso demais.")
 eid=str(uuid.uuid4()); now=_now()
 with connect() as c:
  c.execute("INSERT INTO evidence_items_v720 VALUES (?,?,?,?,?,?,?,?,?,?)",
   (eid,pid,typ,title,url,identifier,level,summary,limitations,now))
 return {"id":eid,"project_id":pid,"item_type":typ,"title":title,"source_url":url,
  "identifier":identifier,"evidence_level":level,"summary":summary,"limitations":limitations,"created_at":now}
def list_evidence(pid,limit=100):
 limit=max(1,min(int(limit),300))
 with connect() as c:
  rows=c.execute("SELECT * FROM evidence_items_v720 WHERE project_id=? ORDER BY created_at DESC LIMIT ?",(pid,limit)).fetchall()
 return [dict(r) for r in rows]
def add_claim(d):
 pid=str(d.get("project_id","")).strip(); claim=str(d.get("claim","")).strip()
 ids=d.get("evidence_item_ids") or []; confidence=str(d.get("confidence","not_assessed")).strip()
 rationale=str(d.get("rationale","")).strip()
 if not _project_exists(pid): raise ValueError("Projeto não encontrado.")
 if not 10<=len(claim)<=1200: raise ValueError("Afirmação inválida.")
 if confidence not in CONFIDENCE: raise ValueError("Nível de confiança inválido.")
 if not 5<=len(rationale)<=2000: raise ValueError("Justificativa inválida.")
 if len(ids)>20 or any(not isinstance(x,str) for x in ids): raise ValueError("Lista de evidências inválida.")
 if ids:
  placeholders=",".join("?" for _ in ids)
  with connect() as c:
   rows=c.execute(f"SELECT id FROM evidence_items_v720 WHERE project_id=? AND id IN ({placeholders})",[pid,*ids]).fetchall()
  found={r["id"] for r in rows}
  if found!=set(ids): raise ValueError("Todas as fontes vinculadas devem pertencer ao mesmo projeto.")
 cid=str(uuid.uuid4()); now=_now()
 with connect() as c:
  c.execute("INSERT INTO evidence_claims_v720 VALUES (?,?,?,?,?,?,?)",
   (cid,pid,claim, __import__("json").dumps(ids),confidence,rationale,now))
 return {"id":cid,"project_id":pid,"claim":claim,"evidence_item_ids":ids,
  "confidence":confidence,"rationale":rationale,"created_at":now}
def list_claims(pid,limit=100):
 import json
 limit=max(1,min(int(limit),300))
 with connect() as c:
  rows=c.execute("SELECT * FROM evidence_claims_v720 WHERE project_id=? ORDER BY created_at DESC LIMIT ?",(pid,limit)).fetchall()
 return [{**dict(r),"evidence_item_ids":json.loads(r["evidence_item_ids"])} for r in rows]
def project_report(pid):
 if not _project_exists(pid): raise ValueError("Projeto não encontrado.")
 with connect() as c: p=c.execute("SELECT * FROM evidence_projects_v720 WHERE id=?",(pid,)).fetchone()
 items=list_evidence(pid,300); claims=list_claims(pid,300)
 linked={x for c in claims for x in c["evidence_item_ids"]}
 return {"project":dict(p),"summary":{"evidence_items":len(items),"claims":len(claims),
  "claims_without_linked_sources":sum(1 for c in claims if not c["evidence_item_ids"]),
  "sources_not_linked_to_claims":sum(1 for i in items if i["id"] not in linked)},
  "evidence_items":items,"claims":claims,
  "interpretation_note":"Este relatório organiza registros humanos; não verifica a veracidade, qualidade metodológica ou causalidade das fontes automaticamente."}
