"""JARVIS 7.43: linked UIA workflows, semantic local indexing and resumable orchestration."""
from __future__ import annotations
import hashlib, json, re, uuid, mimetypes, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone
from .database import connect, audit
from .config import ROOT
from . import julia_workspace_v742 as v742

MAX_DOC=12*1024*1024
ALLOWED={'.pdf','.txt','.md','.csv','.json','.png','.jpg','.jpeg','.webp','.docx','.xlsx','.pptx'}
TOOLS={
 'inspect_desktop': {'label':'Inspecionar janelas e controles autorizados','kind':'desktop_read'},
 'invoke_control': {'label':'Acionar controle UIA específico após aprovação','kind':'desktop_action'},
 'index_document': {'label':'Indexar documento local autorizado','kind':'memory'},
 'prepare_report': {'label':'Consolidar relatório da tarefa','kind':'report'},
 'android_handoff': {'label':'Enviar resultado ao dispositivo pareado','kind':'android'},
}
def now(): return datetime.now(timezone.utc).isoformat()
def init_v743():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS julia_semantic_chunks_v743(id TEXT PRIMARY KEY,ref_id TEXT NOT NULL,chunk_no INTEGER NOT NULL,text TEXT NOT NULL,tokens TEXT NOT NULL,created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_orchestrator_runs_v743(id TEXT PRIMARY KEY,workflow_id TEXT NOT NULL,status TEXT NOT NULL,plan_json TEXT NOT NULL,last_error TEXT NOT NULL DEFAULT '',updated_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_uia_workflow_bindings_v743(ticket_id TEXT PRIMARY KEY,workflow_id TEXT NOT NULL,step_id TEXT NOT NULL,created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_mobile_results_v743(id TEXT PRIMARY KEY,device_id TEXT NOT NULL,workflow_id TEXT NOT NULL,result_json TEXT NOT NULL,created_at TEXT NOT NULL)''')
def _tokens(s): return list(dict.fromkeys(re.findall(r'[a-zA-ZÀ-ÿ0-9_]{3,}',str(s).lower())))[:300]
def _safe_file(uri):
    p=Path(str(uri)).expanduser().resolve()
    allowed_roots=[(ROOT/'data'/'mobile_shared').resolve(),(ROOT/'workspace').resolve(),(ROOT/'data'/'documents').resolve()]
    if not any(p==r or r in p.parents for r in allowed_roots): raise PermissionError('Arquivo fora das pastas locais autorizadas para indexação.')
    if p.suffix.lower() not in ALLOWED or not p.is_file(): raise ValueError('Arquivo inexistente ou formato não permitido.')
    if p.stat().st_size>MAX_DOC: raise ValueError('Arquivo excede 12 MB.')
    return p
def _extract(p):
    ext=p.suffix.lower()
    if ext in {'.txt','.md','.csv','.json'}: return p.read_text('utf-8',errors='replace')
    if ext in {'.docx','.xlsx','.pptx'}:
        parts=[]
        try:
            with zipfile.ZipFile(p) as z:
                infos=z.infolist()
                if sum(x.file_size for x in infos)>30*1024*1024: raise ValueError('Documento compactado excede o limite de extração.')
                if ext=='.docx': names=['word/document.xml']
                elif ext=='.pptx': names=sorted(n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide[0-9]+\.xml',n))
                else: names=['xl/sharedStrings.xml']+[n for n in z.namelist() if re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml',n)]
                for name in names:
                    if name not in z.namelist(): continue
                    root=ET.fromstring(z.read(name))
                    parts.extend(x.text or '' for x in root.iter() if x.tag.endswith('}t') or x.tag.endswith('}v'))
        except zipfile.BadZipFile as e: raise ValueError('Arquivo Office inválido.') from e
        return '\n'.join(parts)
    if ext=='.pdf':
        try:
            from pypdf import PdfReader
            reader=PdfReader(str(p)); return '\n'.join((page.extract_text() or '') for page in reader.pages[:100])
        except ImportError: raise RuntimeError('Para indexar PDF, instale pypdf no ambiente Windows.')
    if ext in {'.png','.jpg','.jpeg','.webp'}:
        # OCR is opt-in and only attempted when pytesseract and the local OCR engine exist.
        try:
            from PIL import Image
            import pytesseract
            return pytesseract.image_to_string(Image.open(p))
        except Exception: return f'[Imagem sem OCR disponível: {p.name}. Referência visual preservada; texto não extraído.]'
    return ''
def index_local_document(uri,task_id='',permission='private'):
    p=_safe_file(uri); raw=p.read_bytes(); digest=hashlib.sha256(raw).hexdigest(); text=_extract(p)[:500000]
    ref=v742.add_memory_reference('image' if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'} else 'document',p.name,str(p),digest,task_id,permission)
    pieces=[text[i:i+1800] for i in range(0,len(text),1500)] if text.strip() else []
    with connect() as c:
        for n,piece in enumerate(pieces):
            cid=uuid.uuid4().hex
            c.execute('INSERT INTO julia_semantic_chunks_v743 VALUES(?,?,?,?,?,?)',(cid,ref['reference_id'],n,piece,json.dumps(_tokens(piece)),now()))
            try:
                from . import julia_workspace_v744 as v744
                v744.embed_new_chunk(cid,piece)
            except Exception: pass
            try:
                from . import julia_workspace_v745 as v745
                v745.index_chunk(cid,piece)
            except Exception: pass
    audit('julia_semantic_document_indexed',f"{p.name}:{len(pieces)} chunks")
    return {'reference':ref,'sha256':digest,'chunks_indexed':len(pieces),'characters_extracted':len(text),'ocr':'available' if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'} and pieces else 'not_run_or_unavailable'}
def search_memory(query,task_id='',limit=12):
    terms=set(_tokens(query))
    if not terms: return {'results':[]}
    with connect() as c:
        rows=c.execute('''SELECT ch.*,r.title,r.uri,r.device_scope,r.task_id FROM julia_semantic_chunks_v743 ch JOIN julia_memory_refs_v742 r ON r.id=ch.ref_id ORDER BY ch.created_at DESC LIMIT 5000''').fetchall()
    scored=[]
    for row in rows:
        if task_id and row['task_id'] not in {'',str(task_id)}: continue
        if row['device_scope']=='private': continue
        have=set(json.loads(row['tokens'])); score=len(terms&have)/max(1,len(terms))
        if score: scored.append({'score':round(score,3),'title':row['title'],'uri':row['uri'],'excerpt':row['text'][:600],'reference_id':row['ref_id']})
    scored.sort(key=lambda x:x['score'],reverse=True)
    return {'query':query,'results':scored[:max(1,min(int(limit),30))],'method':'local_token_overlap_not_embedding'}
def plan_tools_for_workflow(wid):
    data=v742.get_workflow(wid); plan=[]
    for step in data['steps']:
        t=step['title'].lower(); chosen='prepare_report'
        if any(k in t for k in ('janela','desktop','aplicativo','controle','botão','botao')): chosen='inspect_desktop'
        elif any(k in t for k in ('documento','pdf','imagem','indexar','pesquisa','referência','referencia')): chosen='index_document'
        elif any(k in t for k in ('android','celular','notificação','notificacao','compartilhar')): chosen='android_handoff'
        elif any(k in t for k in ('acionar','confirmar','salvar','executar','invocar')): chosen='invoke_control'
        plan.append({'step_id':step['id'],'step_title':step['title'],'tool_id':chosen,'tool':TOOLS[chosen]['label'],'requires_confirmation':chosen in {'invoke_control','android_handoff'},'status':step['status']})
    rid=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_orchestrator_runs_v743 VALUES(?,?,?,?,?,?)',(rid,wid,'planned',json.dumps(plan,ensure_ascii=False),'',now()))
    return {'run_id':rid,'workflow_id':wid,'plan':plan,'execution':'plan_only; each external action requires its own approval'}
def run_status(run_id):
    with connect() as c: r=c.execute('SELECT * FROM julia_orchestrator_runs_v743 WHERE id=?',(run_id,)).fetchone()
    if not r: raise KeyError('Execução não encontrada.')
    return {**dict(r),'plan':json.loads(r['plan_json'])}
def update_run(run_id,status,error=''):
    if status not in {'planned','running','paused','blocked','completed','failed'}: raise ValueError('Estado inválido.')
    with connect() as c: cur=c.execute('UPDATE julia_orchestrator_runs_v743 SET status=?,last_error=?,updated_at=? WHERE id=?',(status,str(error)[:2000],now(),run_id))
    if not cur.rowcount: raise KeyError('Execução não encontrada.')
    audit('julia_orchestrator_run_update',f'{run_id}:{status}')
    return run_status(run_id)
def prepare_linked_uia(wid,sid,title,pid,automation_id,control_type='Button'):
    flow=v742.get_workflow(wid)
    if not any(x['id']==sid for x in flow['steps']): raise KeyError('Etapa não pertence ao fluxo informado.')
    ticket=v742.prepare_uia_invoke(title,int(pid),automation_id,control_type)
    with connect() as c: c.execute('INSERT INTO julia_uia_workflow_bindings_v743 VALUES(?,?,?,?)',(ticket['ticket_id'],wid,sid,now()))
    v742.checkpoint(wid,sid,'in_progress','Controle UIA identificado; aguardando aprovação individual.',ticket['ticket_id'])
    return {**ticket,'workflow_id':wid,'step_id':sid}
def confirm_linked_uia(ticket_id,confirmed=False):
    with connect() as c: binding=c.execute('SELECT * FROM julia_uia_workflow_bindings_v743 WHERE ticket_id=?',(ticket_id,)).fetchone()
    if not binding: raise KeyError('Vínculo do ticket com o fluxo não encontrado.')
    result=v742.confirm_uia_invoke(ticket_id,confirmed)
    if result.get('executed'):
        v742.checkpoint(binding['workflow_id'],binding['step_id'],'completed','Controle UIA acionado após confirmação; método: '+result.get('method','UIA'),ticket_id)
    return {**result,'workflow_id':binding['workflow_id'],'step_id':binding['step_id']}

def record_android_result(device_id,workflow_id,result):
    payload=json.dumps(result,ensure_ascii=False)[:12000]; rid=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_mobile_results_v743 VALUES(?,?,?,?,?)',(rid,str(device_id)[:120],str(workflow_id)[:100],payload,now()))
    audit('julia_android_result_received',f'{device_id}:{workflow_id}')
    return {'result_id':rid,'stored':True,'workflow_id':workflow_id}
def recover_interrupted_runs():
    """Mark runs left in running state by a process restart as paused, never auto-execute them."""
    with connect() as c:
        rows=c.execute("SELECT id FROM julia_orchestrator_runs_v743 WHERE status='running'").fetchall()
        c.execute("UPDATE julia_orchestrator_runs_v743 SET status='paused',last_error='Processo reiniciado; revisão necessária antes da retomada.',updated_at=? WHERE status='running'",(now(),))
    return {'recovered':len(rows),'run_ids':[r['id'] for r in rows],'automatic_execution':False}
def resume_run(run_id):
    current=run_status(run_id)
    if current['status'] not in {'paused','planned','blocked'}: raise ValueError('Somente execuções pausadas, planejadas ou bloqueadas podem ser retomadas.')
    return update_run(run_id,'running','Retomada autorizada; etapas externas continuam exigindo aprovação.')

def capabilities():
    return {'desktop_operator':'UIA inspection linked to workflow plan; InvokePattern confirmation remains per action','android':'result callback endpoint; native notifications/intents require Android client implementation and physical test','semantic_memory':'local text extraction; optional pypdf and optional pytesseract; token-overlap retrieval, no embeddings','orchestrator':'keyword-assisted allowlisted tool planning; resumable run state; no autonomous unrestricted tool execution','julia_3d':'Blender generator remains heuristic; Blender unavailable in this build environment; no validated rigged GLB claimed'}
