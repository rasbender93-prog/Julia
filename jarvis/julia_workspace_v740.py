"""JARVIS 7.40: supervised, resumable Julia engineering workspace orchestration."""
from __future__ import annotations
import json, re, uuid
from datetime import datetime, timezone
from .database import connect

_ID=re.compile(r'^[0-9a-f]{32}$')
MAX_TEXT=4000
TEMPLATES={
 'engineering':[
  ('scope','Definir objetivo e escopo','planning'),
  ('cad_inspection','Consultar projeto e árvore CAD','read_only'),
  ('parameters','Registrar parâmetros e unidades','record'),
  ('sketch_plan','Preparar proposta de sketch','preview'),
  ('firmware_review','Organizar e revisar firmware correspondente','read_only'),
  ('validation','Registrar validações e pendências','review'),
  ('report','Consolidar relatório final','report')],
 'research':[
  ('question','Definir pergunta de pesquisa','planning'),
  ('sources','Registrar fontes e evidências','record'),
  ('analysis','Sintetizar resultados e limitações','review'),
  ('report','Consolidar relatório','report')]
}
def _now(): return datetime.now(timezone.utc).isoformat()
def _id(v):
 if not isinstance(v,str) or not _ID.fullmatch(v): raise ValueError('Identificador inválido.')
 return v
def init_v740():
 with connect() as c:
  c.execute('''CREATE TABLE IF NOT EXISTS julia_workflows_v740(id TEXT PRIMARY KEY,title TEXT NOT NULL,kind TEXT NOT NULL,status TEXT NOT NULL,project_ref TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL,updated_at TEXT NOT NULL,created_by TEXT NOT NULL DEFAULT 'user')''')
  c.execute('''CREATE TABLE IF NOT EXISTS julia_workflow_steps_v740(id INTEGER PRIMARY KEY AUTOINCREMENT,workflow_id TEXT NOT NULL,step_key TEXT NOT NULL,title TEXT NOT NULL,action_type TEXT NOT NULL,status TEXT NOT NULL,approval_required INTEGER NOT NULL DEFAULT 0,approved_at TEXT,completed_at TEXT,notes TEXT NOT NULL DEFAULT '',FOREIGN KEY(workflow_id) REFERENCES julia_workflows_v740(id))''')
  c.execute('''CREATE TABLE IF NOT EXISTS julia_workflow_artifacts_v740(id INTEGER PRIMARY KEY AUTOINCREMENT,workflow_id TEXT NOT NULL,step_key TEXT NOT NULL,name TEXT NOT NULL,description TEXT NOT NULL,uri TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL,FOREIGN KEY(workflow_id) REFERENCES julia_workflows_v740(id))''')
def create_workflow(title,kind='engineering',project_ref='',created_by='user'):
 title=str(title).strip()[:160]
 if not title: raise ValueError('Informe o título da tarefa.')
 if kind not in TEMPLATES: raise ValueError('Tipo de fluxo não suportado.')
 wid=uuid.uuid4().hex; now=_now()
 with connect() as c:
  c.execute('INSERT INTO julia_workflows_v740 VALUES(?,?,?,?,?,?,?,?)',(wid,title,kind,'active',str(project_ref)[:240],now,now,str(created_by)[:80]))
  for key,label,atype in TEMPLATES[kind]:
   approval=1 if atype in {'preview','report'} else 0
   c.execute('INSERT INTO julia_workflow_steps_v740(workflow_id,step_key,title,action_type,status,approval_required) VALUES(?,?,?,?,?,?)',(wid,key,label,atype,'pending',approval))
 return get_workflow(wid)
def get_workflow(workflow_id):
 wid=_id(workflow_id)
 with connect() as c:
  row=c.execute('SELECT * FROM julia_workflows_v740 WHERE id=?',(wid,)).fetchone()
  if not row: raise KeyError('Fluxo não encontrado.')
  steps=c.execute('SELECT * FROM julia_workflow_steps_v740 WHERE workflow_id=? ORDER BY id',(wid,)).fetchall()
  arts=c.execute('SELECT * FROM julia_workflow_artifacts_v740 WHERE workflow_id=? ORDER BY id',(wid,)).fetchall()
 result=dict(row); result['steps']=[dict(x) for x in steps]; result['artifacts']=[dict(x) for x in arts]
 return result
def list_workflows(limit=30):
 limit=max(1,min(int(limit),100))
 with connect() as c: rows=c.execute('SELECT id,title,kind,status,project_ref,created_at,updated_at FROM julia_workflows_v740 ORDER BY updated_at DESC LIMIT ?',(limit,)).fetchall()
 return [dict(x) for x in rows]
def approve_step(workflow_id,step_key,confirmed=False):
 wid=_id(workflow_id)
 if not confirmed: return {'approval_required':True,'message':'Confirme explicitamente a aprovação desta etapa.'}
 with connect() as c:
  row=c.execute('SELECT status,approval_required FROM julia_workflow_steps_v740 WHERE workflow_id=? AND step_key=?',(wid,step_key)).fetchone()
  if not row: raise KeyError('Etapa não encontrada.')
  if row['status']=='completed': return {'approved':True,'already_completed':True}
  c.execute("UPDATE julia_workflow_steps_v740 SET status='approved',approved_at=? WHERE workflow_id=? AND step_key=?",(_now(),wid,step_key))
  c.execute('UPDATE julia_workflows_v740 SET updated_at=? WHERE id=?',(_now(),wid))
 return {'approved':True,'step_key':step_key,'execution':'not_performed'}
def complete_step(workflow_id,step_key,notes='',confirmed=False):
 wid=_id(workflow_id); notes=str(notes).strip()[:MAX_TEXT]
 if not confirmed: return {'confirmation_required':True,'message':'Confirme que a etapa foi executada e revisada.'}
 with connect() as c:
  row=c.execute('SELECT status,approval_required FROM julia_workflow_steps_v740 WHERE workflow_id=? AND step_key=?',(wid,step_key)).fetchone()
  if not row: raise KeyError('Etapa não encontrada.')
  if row['approval_required'] and row['status']!='approved': raise ValueError('Esta etapa exige aprovação antes da conclusão.')
  c.execute("UPDATE julia_workflow_steps_v740 SET status='completed',completed_at=?,notes=? WHERE workflow_id=? AND step_key=?",(_now(),notes,wid,step_key))
  remaining=c.execute("SELECT COUNT(*) n FROM julia_workflow_steps_v740 WHERE workflow_id=? AND status!='completed'",(wid,)).fetchone()['n']
  status='completed' if remaining==0 else 'active'
  c.execute('UPDATE julia_workflows_v740 SET status=?,updated_at=? WHERE id=?',(status,_now(),wid))
 return {'completed':True,'workflow_status':status}
def add_artifact(workflow_id,step_key,name,description,uri=''):
 wid=_id(workflow_id); name=str(name).strip()[:160]; description=str(description).strip()[:MAX_TEXT]; uri=str(uri).strip()[:500]
 if not name or not description: raise ValueError('Nome e descrição do artefato são obrigatórios.')
 with connect() as c:
  if not c.execute('SELECT 1 FROM julia_workflows_v740 WHERE id=?',(wid,)).fetchone(): raise KeyError('Fluxo não encontrado.')
  if not c.execute('SELECT 1 FROM julia_workflow_steps_v740 WHERE workflow_id=? AND step_key=?',(wid,step_key)).fetchone(): raise KeyError('Etapa não encontrada.')
  c.execute('INSERT INTO julia_workflow_artifacts_v740(workflow_id,step_key,name,description,uri,created_at) VALUES(?,?,?,?,?,?)',(wid,step_key,name,description,uri,_now()))
  c.execute('UPDATE julia_workflows_v740 SET updated_at=? WHERE id=?',(_now(),wid))
 return {'saved':True,'workflow_id':wid,'step_key':step_key}
def pause_workflow(workflow_id,confirmed=False):
 wid=_id(workflow_id)
 if not confirmed: return {'confirmation_required':True}
 with connect() as c:
  cur=c.execute("UPDATE julia_workflows_v740 SET status='paused',updated_at=? WHERE id=? AND status='active'",(_now(),wid))
  if not cur.rowcount: raise ValueError('Fluxo não está ativo.')
 return {'paused':True}
def resume_workflow(workflow_id,confirmed=False):
 wid=_id(workflow_id)
 if not confirmed: return {'confirmation_required':True}
 with connect() as c:
  cur=c.execute("UPDATE julia_workflows_v740 SET status='active',updated_at=? WHERE id=? AND status='paused'",(_now(),wid))
  if not cur.rowcount: raise ValueError('Fluxo não está pausado.')
 return {'resumed':True}
def report_markdown(workflow_id):
 w=get_workflow(workflow_id); lines=[f"# {w['title']}",f"- Tipo: {w['kind']}",f"- Status: {w['status']}",f"- Projeto: {w['project_ref'] or 'não informado'}",'', '## Etapas']
 for s in w['steps']: lines += [f"### {s['title']}",f"- Status: {s['status']}",f"- Aprovação necessária: {'sim' if s['approval_required'] else 'não'}",f"- Registro: {s['notes'] or 'sem registro'}"]
 lines += ['', '## Artefatos']
 for a in w['artifacts']: lines.append(f"- **{a['name']}** ({a['step_key']}): {a['description']} {a['uri']}")
 lines += ['', '## Limitações', '- Este relatório consolida registros fornecidos e não certifica a validade técnica dos arquivos, simulações ou firmware.', '- Nenhuma macro CAD, gravação de placa ou operação externa é executada automaticamente por este módulo.']
 return '\n'.join(lines)
