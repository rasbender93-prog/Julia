"""JARVIS 7.25: virtual embedded-systems learning and design workspace.
Software-only project records and synthetic logic simulation; no hardware control,
firmware flashing, electrical wiring instructions, or device access.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timezone
from .database import connect

PLATFORMS = {
 "arduino": {"name":"Arduino", "role":"Microcontroladores e prototipagem educacional", "languages":["Arduino C/C++"], "tooling":["Arduino IDE", "PlatformIO"], "virtual_scope":"estrutura de sketch, lógica e testes unitários simulados"},
 "esp32": {"name":"ESP32", "role":"Sistemas embarcados conectados e IoT", "languages":["Arduino C/C++", "ESP-IDF C/C++", "MicroPython"], "tooling":["Arduino IDE", "ESP-IDF", "PlatformIO"], "virtual_scope":"máquina de estados, eventos e telemetria sintética; sem rádio ou periféricos reais"},
 "raspberry_pi": {"name":"Raspberry Pi", "role":"Computação embarcada Linux e integração de serviços", "languages":["Python", "C/C++", "JavaScript"], "tooling":["Raspberry Pi OS", "Python virtual environments", "VS Code"], "virtual_scope":"serviços, filas, APIs e processamento de dados sintéticos"}
}
PROJECT_TYPES={"sensor_dashboard","data_logger_concept","iot_monitor_concept","edge_processing","biomaterials_data_pipeline","educational_exercise","other"}
ARTIFACT_KINDS={"architecture_note","pseudocode","source_excerpt","test_case","simulation_result","interface_contract","risk_review","other"}
EVIDENCE={"concept","synthetic_simulation","user_supplied_result","documentation_reference","not_assessed"}

def _now(): return datetime.now(timezone.utc).isoformat()
def init_v725():
 with connect() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS embedded_projects_v725(
   id TEXT PRIMARY KEY,title TEXT NOT NULL,platform TEXT NOT NULL,project_type TEXT NOT NULL,objective TEXT NOT NULL,description TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
  c.execute("""CREATE TABLE IF NOT EXISTS embedded_artifacts_v725(
   id TEXT PRIMARY KEY,project_id TEXT NOT NULL,kind TEXT NOT NULL,title TEXT NOT NULL,content TEXT NOT NULL,evidence TEXT NOT NULL,source_url TEXT NOT NULL,limitations TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(project_id) REFERENCES embedded_projects_v725(id))""")

def status():
 return {"module":"JARVIS 7.25 Embedded Systems Virtual Lab","available":True,"platforms":PLATFORMS,"project_types":sorted(PROJECT_TYPES),"artifact_kinds":sorted(ARTIFACT_KINDS),"evidence_classes":sorted(EVIDENCE),"capabilities":["projeto e documentação", "pseudocódigo e trechos de código", "casos de teste", "simulação lógica com dados sintéticos", "contratos de API e telemetria", "integração documental ao pipeline de biomateriais"],"disabled":["acesso a USB/serial", "gravação ou flash de firmware", "controle de GPIO/periféricos", "transmissão Wi-Fi/Bluetooth", "acionamento de motores/aquecedores/bombas", "orientações de montagem elétrica"],"simulation_note":"A simulação é lógica e sintética; não reproduz temporização, características elétricas ou comportamento físico de uma placa real."}

def create_project(d):
 title=str(d.get('title','')).strip(); platform=str(d.get('platform','')).strip(); typ=str(d.get('project_type','other')).strip(); objective=str(d.get('objective','')).strip(); desc=str(d.get('description','')).strip()
 if not 3<=len(title)<=180: raise ValueError('Título deve ter entre 3 e 180 caracteres.')
 if platform not in PLATFORMS: raise ValueError('Plataforma desconhecida.')
 if typ not in PROJECT_TYPES: raise ValueError('Tipo de projeto desconhecido.')
 if not 10<=len(objective)<=1500 or len(desc)>2000: raise ValueError('Objetivo ou descrição fora dos limites.')
 pid=str(uuid.uuid4()); now=_now()
 with connect() as c: c.execute('INSERT INTO embedded_projects_v725 VALUES (?,?,?,?,?,?,?,?)',(pid,title,platform,typ,objective,desc,now,now))
 return {"id":pid,"title":title,"platform":platform,"project_type":typ,"objective":objective,"description":desc,"created_at":now}

def list_projects(limit=100):
 limit=max(1,min(int(limit),250))
 with connect() as c: rows=c.execute('SELECT * FROM embedded_projects_v725 ORDER BY updated_at DESC LIMIT ?',(limit,)).fetchall()
 return [dict(r) for r in rows]

def add_artifact(d):
 pid=str(d.get('project_id','')).strip(); kind=str(d.get('kind','')).strip(); title=str(d.get('title','')).strip(); content=str(d.get('content','')).strip(); evidence=str(d.get('evidence','concept')).strip(); url=str(d.get('source_url','')).strip(); limits=str(d.get('limitations','')).strip()
 from urllib.parse import urlparse
 if kind not in ARTIFACT_KINDS or evidence not in EVIDENCE: raise ValueError('Tipo de artefato ou evidência desconhecido.')
 if not 3<=len(title)<=200 or not 5<=len(content)<=6000: raise ValueError('Título ou conteúdo fora dos limites.')
 if len(limits)>1500 or len(url)>1000: raise ValueError('Limitações ou URL muito extensas.')
 if url and (urlparse(url).scheme!='https' or not urlparse(url).netloc): raise ValueError('A fonte deve usar URL HTTPS.')
 aid=str(uuid.uuid4()); now=_now()
 with connect() as c:
  if not c.execute('SELECT 1 FROM embedded_projects_v725 WHERE id=?',(pid,)).fetchone(): raise ValueError('Projeto não encontrado.')
  c.execute('INSERT INTO embedded_artifacts_v725 VALUES (?,?,?,?,?,?,?,?,?)',(aid,pid,kind,title,content,evidence,url,limits,now))
  c.execute('UPDATE embedded_projects_v725 SET updated_at=? WHERE id=?',(now,pid))
 return {"id":aid,"project_id":pid,"kind":kind,"title":title,"content":content,"evidence":evidence,"source_url":url,"limitations":limits,"created_at":now}

def report(pid):
 with connect() as c:
  p=c.execute('SELECT * FROM embedded_projects_v725 WHERE id=?',(pid,)).fetchone()
  if not p: raise ValueError('Projeto não encontrado.')
  rows=c.execute('SELECT * FROM embedded_artifacts_v725 WHERE project_id=? ORDER BY created_at',(pid,)).fetchall()
 return {"project":dict(p),"artifacts":[dict(r) for r in rows],"summary":{"artifact_count":len(rows),"with_sources":sum(bool(r['source_url']) for r in rows),"synthetic_simulations":sum(r['evidence']=='synthetic_simulation' for r in rows)},"limitations":"Ambiente de software e documentação. Não compila nem grava firmware, não acessa placas e não valida segurança elétrica ou comportamento físico."}

def simulate_logic(d):
 """Tiny deterministic state-transition demo; accepts only abstract named states/events."""
 states=d.get('states'); transitions=d.get('transitions'); initial=str(d.get('initial_state',''))
 if not isinstance(states,list) or not 1<=len(states)<=20 or any(not isinstance(s,str) or not s.strip() or len(s)>40 for s in states) or len(set(states))!=len(states): raise ValueError('Informe de 1 a 20 estados abstratos, únicos.')
 if initial not in states: raise ValueError('Estado inicial deve pertencer à lista de estados.')
 if not isinstance(transitions,list) or len(transitions)>50: raise ValueError('Informe até 50 transições.')
 current=initial; trace=[current]
 for t in transitions:
  if not isinstance(t,dict) or t.get('from')!=current or t.get('to') not in states: raise ValueError('Transição inválida: origem deve corresponder ao estado atual e destino deve existir.')
  event=str(t.get('event','evento'))[:60]; current=t['to']; trace.append(current)
 return {"mode":"synthetic_logic_only","trace":trace,"steps":len(transitions),"final_state":current,"events_used":[str(t.get('event','evento'))[:60] for t in transitions],"physical_equivalence":False,"note":"Demonstração abstrata; não representa sinais elétricos, temporização, firmware executável ou hardware real."}
