"""JARVIS 7.45: configurable local neural embeddings and supervised step runner."""
from __future__ import annotations
import hashlib,json,os,uuid
from datetime import datetime,timezone
from .database import connect,audit
from . import julia_workspace_v742 as v742, julia_workspace_v743 as v743

def now(): return datetime.now(timezone.utc).isoformat()

def init_v745():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS julia_embeddings_v745(chunk_id TEXT PRIMARY KEY,model_id TEXT NOT NULL,dimension INTEGER NOT NULL,vector_json TEXT NOT NULL,created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_step_executions_v745(run_id TEXT NOT NULL,step_id TEXT NOT NULL,status TEXT NOT NULL,approval_id TEXT NOT NULL,result_json TEXT NOT NULL DEFAULT '{}',error TEXT NOT NULL DEFAULT '',updated_at TEXT NOT NULL,PRIMARY KEY(run_id,step_id))''')
        rows=c.execute('SELECT id,text FROM julia_semantic_chunks_v743 WHERE id NOT IN (SELECT chunk_id FROM julia_embeddings_v745)').fetchall()
    for r in rows: index_chunk(r['id'],r['text'])

def _hash_embed(text,dim=384):
    import numpy as np,re
    tokens=re.findall(r'[\wÀ-ÿ]{2,}',str(text).lower()); feats=[]
    for t in tokens:
        feats.append('w:'+t); p='^'+t+'$'; feats.extend('c:'+p[i:i+3] for i in range(max(1,len(p)-2)))
    v=np.zeros(dim,dtype=np.float32)
    for f in feats:
        h=int.from_bytes(hashlib.blake2b(f.encode(),digest_size=8).digest(),'little'); v[h%dim]+=1 if (h>>8)&1 else -1
    n=float(np.linalg.norm(v)); return (v/n if n else v).tolist()

_MODEL_CACHE = {}

def _encode(text):
    """Use only preinstalled local SentenceTransformer weights; cache model in process."""
    path=os.getenv('JARVIS_EMBEDDING_MODEL_PATH','').strip()
    if path:
        try:
            from sentence_transformers import SentenceTransformer
            model_id=os.getenv('JARVIS_EMBEDDING_MODEL_ID') or os.path.basename(path)
            cache_key=(path,model_id)
            model=_MODEL_CACHE.get(cache_key)
            if model is None:
                model=SentenceTransformer(path,device='cpu',local_files_only=True)
                _MODEL_CACHE[cache_key]=model
            vec=model.encode([str(text)],normalize_embeddings=True,convert_to_numpy=True)[0]
            return str(os.getenv('JARVIS_EMBEDDING_MODEL_ID') or os.path.basename(path)),vec.astype('float32').tolist()
        except Exception as exc:
            # Explicit fallback; surfaced to caller via model id.
            return 'hash-ngram-384-fallback:'+type(exc).__name__,_hash_embed(text)
    return 'hash-ngram-384',_hash_embed(text)

def index_chunk(chunk_id,text):
    model,vec=_encode(text)
    with connect() as c: c.execute('INSERT OR REPLACE INTO julia_embeddings_v745 VALUES(?,?,?,?,?)',(chunk_id,model,len(vec),json.dumps(vec),now()))
    return {'chunk_id':chunk_id,'model':model,'dimension':len(vec)}

def semantic_search(query,task_id='',limit=10):
    import numpy as np
    model,q=_encode(query); results=[]
    with connect() as c:
        rows=c.execute('''SELECT ch.id,ch.ref_id,ch.text,r.title,r.uri,r.device_scope,r.task_id,e.model_id,e.dimension,e.vector_json FROM julia_semantic_chunks_v743 ch JOIN julia_embeddings_v745 e ON e.chunk_id=ch.id JOIN julia_memory_refs_v742 r ON r.id=ch.ref_id''').fetchall()
    for r in rows:
        if r['device_scope']=='private' or (task_id and r['task_id'] not in ('',task_id)): continue
        if r['dimension']!=len(q) or r['model_id']!=model: continue
        score=float(np.dot(np.asarray(q,dtype='float32'),np.asarray(json.loads(r['vector_json']),dtype='float32')))
        if score>0.08: results.append({'score':round(score,4),'title':r['title'],'uri':r['uri'],'excerpt':r['text'][:700],'reference_id':r['ref_id'],'chunk_id':r['id'],'embedding_model':model})
    results.sort(key=lambda x:x['score'],reverse=True)
    return {'query':query,'results':results[:max(1,min(int(limit),30))],'model':model,'dimension':len(q),'method':'local_sentence_transformer' if not model.startswith('hash-ngram') else 'local_hash_ngram_fallback','external_api':False}

def prepare_step(run_id,step_id):
    run=v743.run_status(run_id); plan=run['plan']; step=next((x for x in plan if x['step_id']==step_id),None)
    if not step: raise KeyError('Etapa não pertence à execução.')
    if run['status'] not in {'planned','paused','running'}: raise ValueError('Execução não está em estado retomável.')
    approval=uuid.uuid4().hex
    with connect() as c:
        c.execute('INSERT OR REPLACE INTO julia_step_executions_v745 VALUES(?,?,?,?,?,?,?)',(run_id,step_id,'awaiting_approval',approval,'','',now()))
    return {'run_id':run_id,'step_id':step_id,'tool_id':step['tool_id'],'approval_id':approval,'status':'awaiting_approval','execution_started':False}

def execute_step(run_id,step_id,approval_id,approved,params=None):
    if not approved: return {'executed':False,'status':'awaiting_approval','reason':'Aprovação explícita necessária.'}
    params=params or {}
    if not isinstance(params,dict):
        raise ValueError('Parâmetros da etapa devem ser um objeto.')
    run=v743.run_status(run_id); step=next((x for x in run['plan'] if x['step_id']==step_id),None)
    if not step: raise KeyError('Etapa não pertence à execução.')
    # Atomically consume the one-time approval before doing any work. A plain
    # SELECT followed by execution allowed two concurrent requests to pass the
    # same approval check. The conditional UPDATE is the concurrency boundary.
    with connect() as c:
        claimed=c.execute(
            "UPDATE julia_step_executions_v745 SET status='running',updated_at=? "
            "WHERE run_id=? AND step_id=? AND approval_id=? AND status='awaiting_approval'",
            (now(),run_id,step_id,approval_id)
        )
        if claimed.rowcount != 1:
            raise ValueError('Aprovação ausente, inválida, expirada ou já utilizada.')
    try:
        tool=step['tool_id']
        if tool=='inspect_desktop':
            data=v742.inspect_windows(min(30,int(params.get('limit',15))))
        elif tool=='index_document':
            data=v743.index_local_document(params.get('uri',''),params.get('task_id',''),'paired_devices' if params.get('share_scope') else 'private')
        elif tool=='prepare_report':
            data={'report':v742.workflow_report(run['workflow_id']),'verified':True}
        elif tool in {'invoke_control','android_handoff'}:
            raise PermissionError('Esta ferramenta exige fluxo específico de confirmação UIA/pareamento; não pode ser executada pelo executor genérico.')
        else: raise ValueError('Ferramenta fora da allowlist.')
        # Verification: output must be a non-empty structured result; external actions have separate verifiers.
        if not isinstance(data,dict) or not data: raise RuntimeError('Resultado não verificável.')
        status='completed'; error=''
    except Exception as exc:
        data={}; status='failed'; error=f'{type(exc).__name__}: {str(exc)[:1000]}'
    with connect() as c:
        c.execute('UPDATE julia_step_executions_v745 SET status=?,result_json=?,error=?,updated_at=? WHERE run_id=? AND step_id=?',(status,json.dumps(data,ensure_ascii=False),error,now(),run_id,step_id))
    v743.update_run(run_id,'paused' if status=='failed' else 'running',error)
    audit('julia_step_execution_v745',f'{run_id}:{step_id}:{status}')
    return {'executed':status=='completed','status':status,'result':data,'error':error,'verified':status=='completed','resume_required':status=='failed'}

def resume_step(run_id,step_id):
    with connect() as c: row=c.execute('SELECT * FROM julia_step_executions_v745 WHERE run_id=? AND step_id=?',(run_id,step_id)).fetchone()
    if not row or row['status'] not in {'failed','blocked'}: raise ValueError('Somente etapa com falha/bloqueio pode ser retomada.')
    with connect() as c: c.execute("UPDATE julia_step_executions_v745 SET status='awaiting_approval',approval_id=?,error='',updated_at=? WHERE run_id=? AND step_id=?",(uuid.uuid4().hex,now(),run_id,step_id))
    with connect() as c: new=c.execute('SELECT approval_id FROM julia_step_executions_v745 WHERE run_id=? AND step_id=?',(run_id,step_id)).fetchone()['approval_id']
    v743.update_run(run_id,'paused','Retomada preparada; requer nova aprovação.')
    return {'run_id':run_id,'step_id':step_id,'approval_id':new,'status':'awaiting_approval','requires_new_approval':True}

def capabilities():
    path=os.getenv('JARVIS_EMBEDDING_MODEL_PATH','').strip()
    return {'version':'7.46.0','neural_encoder':'optional_local_sentence_transformers','configured_model_path':bool(path),'network_downloads':False,'fallback':'hash-ngram-384','supervised_execution':True,'generic_shell':False,'tools':['inspect_desktop','index_document','prepare_report'],'resume_requires_new_approval':True}
