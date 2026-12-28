"""JARVIS 7.42: accessible Windows UIA, multimodal references and auditable task orchestration."""
from __future__ import annotations
import hashlib, json, os, platform, re, uuid
from pathlib import Path
from datetime import datetime, timezone
from .database import connect, audit
from .config import ROOT

MAX_REF=100
SAFE_ACTIONS={'invoke'}
def now(): return datetime.now(timezone.utc).isoformat()

def init_v742():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS julia_uia_tickets_v742(id TEXT PRIMARY KEY,window_title TEXT NOT NULL,process_id INTEGER NOT NULL,automation_id TEXT NOT NULL,control_type TEXT NOT NULL,action TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_memory_refs_v742(id TEXT PRIMARY KEY,kind TEXT NOT NULL,title TEXT NOT NULL,uri TEXT NOT NULL,sha256 TEXT NOT NULL,task_id TEXT NOT NULL DEFAULT '',device_scope TEXT NOT NULL DEFAULT 'private',created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_workflows_v742(id TEXT PRIMARY KEY,title TEXT NOT NULL,goal TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_workflow_steps_v742(id TEXT PRIMARY KEY,workflow_id TEXT NOT NULL,seq INTEGER NOT NULL,title TEXT NOT NULL,status TEXT NOT NULL,checkpoint TEXT NOT NULL DEFAULT '',artifact_ref TEXT NOT NULL DEFAULT '',updated_at TEXT NOT NULL,FOREIGN KEY(workflow_id) REFERENCES julia_workflows_v742(id))''')

def _uia_app():
    if platform.system()!='Windows': raise RuntimeError('Windows UI Automation só funciona no Windows.')
    try:
        from pywinauto import Desktop
        return Desktop(backend='uia')
    except ImportError as e: raise RuntimeError('Instale pywinauto no Windows para habilitar UI Automation.') from e

def inspect_windows(max_windows=30):
    desktop=_uia_app(); out=[]
    for w in desktop.windows(visible_only=True)[:max_windows]:
        try:
            info=w.element_info
            out.append({'title':str(info.name or '')[:240],'process_id':int(info.process_id or 0),'class_name':str(info.class_name or '')[:120],'control_type':str(info.control_type or '')[:80]})
        except Exception: continue
    return {'windows':out,'mode':'read_only_accessibility_tree','arbitrary_input':False}

def inspect_controls(title,process_id,limit=100):
    desktop=_uia_app(); matches=[]
    for w in desktop.windows(visible_only=True):
        try:
            i=w.element_info
            if str(i.name or '')==str(title) and int(i.process_id or 0)==int(process_id):
                for el in w.descendants()[:limit]:
                    e=el.element_info
                    matches.append({'name':str(e.name or '')[:180],'automation_id':str(e.automation_id or '')[:120],'control_type':str(e.control_type or '')[:80],'enabled':bool(e.enabled),'offscreen':bool(e.offscreen)})
                break
        except Exception: continue
    return {'controls':matches,'window_title':title,'process_id':int(process_id)}

def prepare_uia_invoke(title,process_id,automation_id,control_type='Button'):
    title=str(title)[:240]; aid=str(automation_id)[:120]; ctype=str(control_type)[:80]
    if not title or not aid or int(process_id)<=0: raise ValueError('Título, PID e AutomationId são obrigatórios.')
    if ctype not in {'Button','MenuItem','Hyperlink','TabItem'}: raise ValueError('Tipo de controle não permitido para Invoke.')
    controls=inspect_controls(title,int(process_id),200)['controls']
    found=[x for x in controls if x['automation_id']==aid and x['control_type']==ctype and x['enabled'] and not x['offscreen']]
    if len(found)!=1: raise ValueError('O identificador não corresponde a exatamente um controle habilitado e visível.')
    tid=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_uia_tickets_v742 VALUES(?,?,?,?,?,?,?,?)',(tid,title,int(process_id),aid,ctype,'invoke','pending',now()))
    return {'ticket_id':tid,'status':'pending_confirmation','target':found[0],'will_execute':False}

def confirm_uia_invoke(ticket_id,confirmed=False):
    if not confirmed: return {'executed':False,'confirmation_required':True}
    with connect() as c:
        row=c.execute('SELECT * FROM julia_uia_tickets_v742 WHERE id=?',(str(ticket_id),)).fetchone()
        if not row: raise KeyError('Ticket UIA não encontrado.')
        if row['status']!='pending': raise ValueError('Ticket já processado.')
        desktop=_uia_app(); target=None
        for w in desktop.windows(visible_only=True):
            try:
                i=w.element_info
                if str(i.name or '')==row['window_title'] and int(i.process_id or 0)==row['process_id']:
                    candidates=[el for el in w.descendants() if str(el.element_info.automation_id or '')==row['automation_id'] and str(el.element_info.control_type or '')==row['control_type']]
                    if len(candidates)==1 and candidates[0].is_enabled() and candidates[0].is_visible(): target=candidates[0]
                    break
            except Exception: continue
        if target is None: raise RuntimeError('Janela/controle mudou; inspeção deve ser refeita.')
        target.invoke()
        c.execute("UPDATE julia_uia_tickets_v742 SET status='executed' WHERE id=?",(str(ticket_id),))
    audit('julia_uia_invoke_confirmed',row['automation_id'])
    return {'executed':True,'method':'UIA InvokePattern','keyboard_or_mouse_injection':False}

def add_memory_reference(kind,title,uri,content_hash,task_id='',device_scope='private'):
    if kind not in {'conversation','image','document','task','report','cad','firmware'}: raise ValueError('Tipo de referência inválido.')
    title=str(title).strip()[:240]; uri=str(uri).strip()[:1000]; digest=str(content_hash).lower()
    if not title or not uri or not re.fullmatch(r'[a-f0-9]{64}',digest): raise ValueError('Título, URI e SHA-256 válido são obrigatórios.')
    if device_scope not in {'private','paired_devices','workspace'}: raise ValueError('Escopo de permissão inválido.')
    rid=uuid.uuid4().hex
    with connect() as c:
        count=c.execute('SELECT COUNT(*) n FROM julia_memory_refs_v742').fetchone()['n']
        if count>=10000: raise ValueError('Limite de referências atingido.')
        c.execute('INSERT INTO julia_memory_refs_v742 VALUES(?,?,?,?,?,?,?,?)',(rid,kind,title,uri,digest,str(task_id)[:100],device_scope,now()))
    return {'reference_id':rid,'kind':kind,'title':title,'permission_scope':device_scope}

def list_memory_references(task_id='',device_scope=None):
    with connect() as c:
        if task_id: rows=c.execute('SELECT * FROM julia_memory_refs_v742 WHERE task_id=? ORDER BY created_at DESC LIMIT 100',(str(task_id),)).fetchall()
        else: rows=c.execute('SELECT * FROM julia_memory_refs_v742 ORDER BY created_at DESC LIMIT 100').fetchall()
    out=[]
    for r in rows:
        d=dict(r)
        if device_scope and d['device_scope']=='private' and device_scope!='owner': continue
        out.append(d)
    return out

def create_workflow(title,goal,steps):
    title=str(title).strip()[:180]; goal=str(goal).strip()[:2000]
    if not title or not goal or not isinstance(steps,list) or not 1<=len(steps)<=30: raise ValueError('Título, objetivo e 1–30 etapas são necessários.')
    wid=uuid.uuid4().hex; stamp=now()
    with connect() as c:
        c.execute('INSERT INTO julia_workflows_v742 VALUES(?,?,?,?,?,?)',(wid,title,goal,'active',stamp,stamp))
        for n,item in enumerate(steps,1):
            label=str(item).strip()[:180]
            if not label: raise ValueError('Etapas não podem ser vazias.')
            c.execute('INSERT INTO julia_workflow_steps_v742 VALUES(?,?,?,?,?,?,?,?)',(uuid.uuid4().hex,wid,n,label,'pending','', '',stamp))
    return get_workflow(wid)

def get_workflow(wid):
    with connect() as c:
        w=c.execute('SELECT * FROM julia_workflows_v742 WHERE id=?',(str(wid),)).fetchone()
        if not w: raise KeyError('Fluxo não encontrado.')
        steps=c.execute('SELECT * FROM julia_workflow_steps_v742 WHERE workflow_id=? ORDER BY seq',(str(wid),)).fetchall()
    return {'workflow':dict(w),'steps':[dict(x) for x in steps]}

def checkpoint(wid,step_id,status,notes='',artifact_ref=''):
    if status not in {'in_progress','blocked','completed','skipped'}: raise ValueError('Estado inválido.')
    with connect() as c:
        row=c.execute('SELECT id FROM julia_workflow_steps_v742 WHERE id=? AND workflow_id=?',(str(step_id),str(wid))).fetchone()
        if not row: raise KeyError('Etapa não encontrada neste fluxo.')
        c.execute('UPDATE julia_workflow_steps_v742 SET status=?,checkpoint=?,artifact_ref=?,updated_at=? WHERE id=?',(status,str(notes)[:4000],str(artifact_ref)[:1000],now(),str(step_id)))
        remaining=c.execute("SELECT COUNT(*) n FROM julia_workflow_steps_v742 WHERE workflow_id=? AND status!='completed' AND status!='skipped'",(str(wid),)).fetchone()['n']
        overall='completed' if remaining==0 else 'active'
        c.execute('UPDATE julia_workflows_v742 SET status=?,updated_at=? WHERE id=?',(overall,now(),str(wid)))
    audit('julia_workflow_checkpoint',f'{wid}:{step_id}:{status}')
    return get_workflow(wid)

def workflow_report(wid):
    data=get_workflow(wid); w=data['workflow']; lines=[f"# {w['title']}",'',f"**Objetivo:** {w['goal']}",f"**Estado:** {w['status']}",'','## Etapas']
    for s in data['steps']:
        lines += [f"### {s['seq']}. {s['title']} — {s['status']}",s['checkpoint'] or 'Sem checkpoint registrado.',f"Referência: {s['artifact_ref'] or 'não informada'}",'']
    return '\n'.join(lines)

def capabilities():
    return {'windows_uia':'read_accessibility_tree_and_confirmed_invoke_only','android':'native_intents_and_share_bridge_source_in_android_project','multimodal_memory':'metadata_and_hash_references_with_permission_scope','orchestration':'persistent_checkpoints_and_markdown_report','julia_3d':'blender_rig_generation_script_included_not_yet_render_validated','safety':'no_arbitrary_shell_no_global_mouse_keyboard_injection'}
