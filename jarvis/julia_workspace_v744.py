"""JARVIS 7.44 local vector retrieval and durable Android event queue."""
from __future__ import annotations
import hashlib, json, re, uuid
from datetime import datetime, timezone
from .database import connect
DIM = 384
def now(): return datetime.now(timezone.utc).isoformat()
def _terms(s): return re.findall(r'[\wÀ-ÿ]{2,}', str(s).lower())
def embed_local(text):
    """Deterministic local signed hash-ngram vector; no network or model download."""
    import numpy as np
    feats=[]
    for token in _terms(text):
        feats.append('w:'+token); padded='^'+token+'$'
        feats.extend('c:'+padded[i:i+3] for i in range(max(1,len(padded)-2)))
    vec=np.zeros(DIM,dtype=np.float32)
    for feature in feats:
        h=int.from_bytes(hashlib.blake2b(feature.encode(),digest_size=8).digest(),'little')
        vec[h % DIM] += 1.0 if (h >> 8) & 1 else -1.0
    norm=float(np.linalg.norm(vec))
    if norm: vec /= norm
    return vec.tolist()
def init_v744():
    with connect() as c:
        c.execute('CREATE TABLE IF NOT EXISTS julia_embeddings_v744(chunk_id TEXT PRIMARY KEY,vector_json TEXT NOT NULL,model TEXT NOT NULL,created_at TEXT NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS julia_mobile_events_v744(event_id TEXT PRIMARY KEY,device_id TEXT NOT NULL,event_type TEXT NOT NULL,payload_json TEXT NOT NULL,created_at TEXT NOT NULL,acked INTEGER NOT NULL DEFAULT 0)')
        c.execute('CREATE INDEX IF NOT EXISTS idx_mobile_events_pending_v744 ON julia_mobile_events_v744(device_id,acked,created_at)')
        rows=c.execute('SELECT id,text FROM julia_semantic_chunks_v743 WHERE id NOT IN (SELECT chunk_id FROM julia_embeddings_v744)').fetchall()
        for row in rows:
            c.execute('INSERT OR IGNORE INTO julia_embeddings_v744 VALUES(?,?,?,?)',(row['id'],json.dumps(embed_local(row['text'])),f'hash-ngram-{DIM}-v1',now()))
def embed_new_chunk(chunk_id,text):
    with connect() as c: c.execute('INSERT OR REPLACE INTO julia_embeddings_v744 VALUES(?,?,?,?)',(chunk_id,json.dumps(embed_local(text)),f'hash-ngram-{DIM}-v1',now()))
def semantic_search(query,task_id='',limit=10):
    import numpy as np
    q=np.asarray(embed_local(query),dtype=np.float32)
    with connect() as c:
        rows=c.execute('SELECT ch.id,ch.ref_id,ch.text,r.title,r.uri,r.device_scope,r.task_id,e.vector_json FROM julia_semantic_chunks_v743 ch JOIN julia_embeddings_v744 e ON e.chunk_id=ch.id JOIN julia_memory_refs_v742 r ON r.id=ch.ref_id').fetchall()
    results=[]
    for row in rows:
        if row['device_scope']=='private' or (task_id and row['task_id'] not in ('',task_id)): continue
        score=float(np.dot(q,np.asarray(json.loads(row['vector_json']),dtype=np.float32)))
        if score>0.04: results.append({'score':round(score,4),'title':row['title'],'uri':row['uri'],'excerpt':row['text'][:700],'reference_id':row['ref_id'],'chunk_id':row['id']})
    results.sort(key=lambda x:x['score'],reverse=True)
    return {'query':query,'results':results[:max(1,min(int(limit),30))],'method':'local_signed_hash_ngram_vector_cosine','model':f'hash-ngram-{DIM}-v1','external_api':False}
def enqueue_mobile_event(device_id,event_type,payload,event_id=''):
    did=str(device_id).strip()[:120]; typ=str(event_type).strip()[:60]
    if not did or typ not in {'file_available','workflow_result','notification','sync_receipt'}: raise ValueError('Dispositivo ou tipo de evento inválido.')
    eid=str(event_id or uuid.uuid4().hex)[:100]; body=json.dumps(payload,ensure_ascii=False)[:50000]
    with connect() as c: c.execute('INSERT OR IGNORE INTO julia_mobile_events_v744 VALUES(?,?,?,?,?,0)',(eid,did,typ,body,now()))
    return {'event_id':eid,'queued':True,'idempotent':True}
def pull_mobile_events(device_id,limit=50):
    lim=max(1,min(int(limit),100))
    with connect() as c: rows=c.execute('SELECT * FROM julia_mobile_events_v744 WHERE device_id=? AND acked=0 ORDER BY created_at LIMIT ?',(str(device_id)[:120],lim)).fetchall()
    return {'events':[{'event_id':r['event_id'],'type':r['event_type'],'payload':json.loads(r['payload_json']),'created_at':r['created_at']} for r in rows],'count':len(rows),'more_pending':len(rows)==lim}
def ack_mobile_events(device_id,event_ids):
    ids=[str(x)[:100] for x in event_ids[:100]] if isinstance(event_ids,list) else []
    if not ids: return {'acked':0}
    with connect() as c:
        marks=','.join('?' for _ in ids); cur=c.execute(f'UPDATE julia_mobile_events_v744 SET acked=1 WHERE device_id=? AND event_id IN ({marks})',(str(device_id)[:120],*ids))
    return {'acked':cur.rowcount}
def capabilities(): return {'version':'7.44.0','local_vector_memory':True,'embedding_model':f'hash-ngram-{DIM}-v1','external_model_or_api':False,'durable_android_event_queue':True,'event_delivery':'at-least-once until explicit acknowledgement'}

def plan_tools_for_goal(workflow_id):
    """Transparent weighted tool selection; plans only, never executes side effects."""
    from . import julia_workspace_v742 as v742, julia_workspace_v743 as v743
    allowed=v743.TOOLS
    flow=v742.get_workflow(workflow_id); plan=[]
    rules={
      'inspect_desktop':['janela','tela','desktop','aplicativo','interface','controle','ler','inspecionar'],
      'invoke_control':['clicar','acionar','confirmar','executar','invocar','salvar','enviar'],
      'index_document':['documento','pdf','arquivo','pesquisar','buscar','memória','memoria','referência','referencia'],
      'android_handoff':['android','celular','notificação','notificacao','sincronizar','compartilhar'],
      'prepare_report':['relatório','relatorio','resumir','documentar','consolidar']}
    for step in flow['steps']:
        words=set(_terms(step['title'])); scores={k:sum(1 for term in terms if any(term in w or w in term for w in words)) for k,terms in rules.items()}
        chosen=max(scores,key=scores.get); confidence=scores[chosen]/max(1,len(words))
        if scores[chosen]==0: chosen='prepare_report'; confidence=0.0
        plan.append({'step_id':step['id'],'step_title':step['title'],'tool_id':chosen,'tool':allowed[chosen]['label'],'confidence':round(confidence,3),'requires_confirmation':chosen in {'invoke_control','android_handoff'},'status':step['status'],'execution':'not_started'})
    rid=uuid.uuid4().hex
    with connect() as c: c.execute('INSERT INTO julia_orchestrator_runs_v743 VALUES(?,?,?,?,?,?)',(rid,workflow_id,'planned',json.dumps(plan,ensure_ascii=False),'',now()))
    return {'run_id':rid,'workflow_id':workflow_id,'plan':plan,'selection':'weighted_keyword_rules_with_confidence','execution':'plan_only; each side effect requires approval'}
