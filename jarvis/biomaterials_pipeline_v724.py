"""JARVIS 7.24: traceable digital lifecycle for biomaterials research.
Digital planning and evidence management only; no wet-lab protocol or process control.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse
from .database import connect

STAGES = [
 {"id":"genomic_question","name":"Projeto genômico","purpose":"Definir pergunta, organismo/contexto documental e hipótese; registrar limites e governança."},
 {"id":"bioinformatics_evidence","name":"Evidência bioinformática e multiômica","purpose":"Associar análises computacionais, registros públicos e referências revisadas."},
 {"id":"biopolymer_candidate","name":"Candidato a biopolímero","purpose":"Descrever classe do polímero e a justificativa documental da escolha."},
 {"id":"material_model","name":"Modelo conceitual do biomaterial","purpose":"Representar unidades, interfaces e propriedades como hipóteses ou dados publicados."},
 {"id":"characterization_plan","name":"Plano de caracterização","purpose":"Listar propriedades de interesse, métodos publicados, unidades e condições de comparabilidade."},
 {"id":"bioprocess_concept","name":"Conceito de bioprocesso","purpose":"Documentar finalidade, entradas/saídas em alto nível, riscos e dependências institucionais."},
 {"id":"bioprocessor_requirements","name":"Requisitos do bioprocessador","purpose":"Definir requisitos funcionais, instrumentação em nível de sistema, supervisão, segurança e validação profissional."},
 {"id":"review_gate","name":"Revisão e decisão","purpose":"Verificar rastreabilidade, incertezas, aprovações e lacunas antes de qualquer atividade física."}
]
STAGE_IDS={s['id'] for s in STAGES}
RECORD_KINDS={"question","dataset_metadata","analysis_summary","publication","hypothesis","material_description","property_record","risk_review","system_requirement","decision","other"}
EVIDENCE_CLASSES={"hypothesis","synthetic_demo","literature_reported","public_database_metadata","computational_result","experimental_result_user_supplied","not_assessed"}

def _now(): return datetime.now(timezone.utc).isoformat()
def init_v724():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS biomaterials_projects_v724(
   id TEXT PRIMARY KEY,title TEXT NOT NULL,objective TEXT NOT NULL,scope TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS biomaterials_records_v724(
   id TEXT PRIMARY KEY,project_id TEXT NOT NULL,stage_id TEXT NOT NULL,kind TEXT NOT NULL,title TEXT NOT NULL,description TEXT NOT NULL,
   evidence_class TEXT NOT NULL,source_url TEXT NOT NULL,identifier TEXT NOT NULL,limitations TEXT NOT NULL,created_at TEXT NOT NULL,
   FOREIGN KEY(project_id) REFERENCES biomaterials_projects_v724(id))""")

def status():
 return {"module":"JARVIS 7.24 Biomaterials Development Pipeline","available":True,"stages":STAGES,
 "record_kinds":sorted(RECORD_KINDS),"evidence_classes":sorted(EVIDENCE_CLASSES),
 "scope":"digital research planning, evidence traceability and conceptual system requirements",
 "physical_bioprocessor_control":False,"wet_lab_protocols":False,"synthesis_or_operational_parameters":False}

def create_project(d):
 title=str(d.get('title','')).strip(); objective=str(d.get('objective','')).strip(); scope=str(d.get('scope','')).strip()
 if not 3<=len(title)<=180: raise ValueError('Título deve ter entre 3 e 180 caracteres.')
 if not 10<=len(objective)<=1500: raise ValueError('Objetivo deve ter entre 10 e 1500 caracteres.')
 if len(scope)>1200: raise ValueError('Escopo muito extenso.')
 pid=str(uuid.uuid4()); now=_now()
 with connect() as c: c.execute('INSERT INTO biomaterials_projects_v724 VALUES (?,?,?,?,?,?,?)',(pid,title,objective,scope,'planning',now,now))
 return {"id":pid,"title":title,"objective":objective,"scope":scope,"status":"planning","created_at":now}

def list_projects(limit=100):
 limit=max(1,min(int(limit),250))
 with connect() as c: rows=c.execute('SELECT * FROM biomaterials_projects_v724 ORDER BY updated_at DESC LIMIT ?',(limit,)).fetchall()
 return [dict(r) for r in rows]

def add_record(d):
 pid=str(d.get('project_id','')).strip(); stage=str(d.get('stage_id','')).strip(); kind=str(d.get('kind','')).strip(); ev=str(d.get('evidence_class','not_assessed')).strip()
 title=str(d.get('title','')).strip(); desc=str(d.get('description','')).strip(); url=str(d.get('source_url','')).strip(); ident=str(d.get('identifier','')).strip(); limits=str(d.get('limitations','')).strip()
 if stage not in STAGE_IDS: raise ValueError('Etapa desconhecida.')
 if kind not in RECORD_KINDS: raise ValueError('Tipo de registro desconhecido.')
 if ev not in EVIDENCE_CLASSES: raise ValueError('Classe de evidência desconhecida.')
 if not 3<=len(title)<=220 or not 5<=len(desc)<=4000: raise ValueError('Título ou descrição fora dos limites.')
 if len(ident)>200 or len(limits)>2000: raise ValueError('Identificador ou limitações muito extensos.')
 if url and (urlparse(url).scheme!='https' or not urlparse(url).netloc): raise ValueError('A fonte deve usar URL HTTPS pública.')
 rid=str(uuid.uuid4()); now=_now()
 with connect() as c:
  if not c.execute('SELECT 1 FROM biomaterials_projects_v724 WHERE id=?',(pid,)).fetchone(): raise ValueError('Projeto não encontrado.')
  c.execute('INSERT INTO biomaterials_records_v724 VALUES (?,?,?,?,?,?,?,?,?,?,?)',(rid,pid,stage,kind,title,desc,ev,url,ident,limits,now))
  c.execute('UPDATE biomaterials_projects_v724 SET updated_at=? WHERE id=?',(now,pid))
 return {"id":rid,"project_id":pid,"stage_id":stage,"kind":kind,"title":title,"description":desc,"evidence_class":ev,"source_url":url,"identifier":ident,"limitations":limits,"created_at":now}

def project_report(pid):
 with connect() as c:
  p=c.execute('SELECT * FROM biomaterials_projects_v724 WHERE id=?',(pid,)).fetchone()
  if not p: raise ValueError('Projeto não encontrado.')
  rows=c.execute('SELECT * FROM biomaterials_records_v724 WHERE project_id=? ORDER BY created_at',(pid,)).fetchall()
 records=[dict(r) for r in rows]; by_stage={s['id']:[] for s in STAGES}
 for r in records: by_stage[r['stage_id']].append(r)
 return {"project":dict(p),"stages":[{**s,"records":by_stage[s['id']],"record_count":len(by_stage[s['id']]),"has_records":bool(by_stage[s['id']])} for s in STAGES],
 "summary":{"records":len(records),"stages_with_records":sum(bool(v) for v in by_stage.values()),"empty_stages":[s['id'] for s in STAGES if not by_stage[s['id']]],"records_without_source":sum(not r['source_url'] for r in records),"hypotheses":sum(r['evidence_class']=='hypothesis' for r in records)},
 "review_note":"A presença de registros não equivale à validação científica nem autoriza execução física. Resultados experimentais são declarações fornecidas pelo usuário e exigem verificação independente."}
