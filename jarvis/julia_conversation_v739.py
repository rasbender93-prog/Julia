"""JARVIS 7.39: resumable, cross-device Julia conversations with explicit context capture."""
from __future__ import annotations
import json, re, uuid
from datetime import datetime, timezone
from .database import connect

MAX_TITLE=120
MAX_MESSAGE=8000
MAX_CONTEXT=12000
_ID=re.compile(r'^[0-9a-f]{32}$')

def _now(): return datetime.now(timezone.utc).isoformat()
def init_v739():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS julia_sessions_v739(
            id TEXT PRIMARY KEY, title TEXT NOT NULL, status TEXT NOT NULL,
            context_json TEXT NOT NULL DEFAULT '{}', created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL, last_device TEXT NOT NULL DEFAULT 'unknown')''')
        c.execute('''CREATE TABLE IF NOT EXISTS julia_session_messages_v739(
            id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
            role TEXT NOT NULL, content TEXT NOT NULL, device TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(session_id) REFERENCES julia_sessions_v739(id))''')

def _valid_id(value):
    if not isinstance(value,str) or not _ID.fullmatch(value): raise ValueError('Identificador de sessão inválido.')
    return value

def create_session(title='Conversa com Julia', device='unknown'):
    title=str(title).strip()[:MAX_TITLE]
    device=str(device).strip()[:80] or 'unknown'
    if not title: raise ValueError('Informe um título para a conversa.')
    sid=uuid.uuid4().hex; now=_now()
    with connect() as c:
        c.execute('INSERT INTO julia_sessions_v739(id,title,status,context_json,created_at,updated_at,last_device) VALUES(?,?,?,?,?,?,?)',
                  (sid,title,'active','{}',now,now,device))
    return {'id':sid,'title':title,'status':'active','created_at':now,'updated_at':now,'last_device':device}

def list_sessions(limit=30):
    limit=max(1,min(int(limit),100))
    with connect() as c:
        rows=c.execute('SELECT id,title,status,created_at,updated_at,last_device FROM julia_sessions_v739 ORDER BY updated_at DESC LIMIT ?', (limit,)).fetchall()
    return [dict(r) for r in rows]

def get_session(session_id, message_limit=80):
    sid=_valid_id(session_id); limit=max(1,min(int(message_limit),200))
    with connect() as c:
        row=c.execute('SELECT * FROM julia_sessions_v739 WHERE id=?',(sid,)).fetchone()
        if not row: raise KeyError('Conversa não encontrada.')
        msgs=c.execute('SELECT role,content,device,created_at FROM julia_session_messages_v739 WHERE session_id=? ORDER BY id DESC LIMIT ?', (sid,limit)).fetchall()
    result=dict(row); result['context']=json.loads(result.pop('context_json') or '{}'); result['messages']=[dict(x) for x in reversed(msgs)]
    return result

def append_message(session_id, role, content, device='unknown'):
    sid=_valid_id(session_id)
    if role not in {'user','assistant','system'}: raise ValueError('Papel de mensagem inválido.')
    if not isinstance(content,str) or not content.strip() or len(content)>MAX_MESSAGE: raise ValueError('Mensagem vazia ou acima do limite de 8.000 caracteres.')
    device=str(device).strip()[:80] or 'unknown'; now=_now()
    with connect() as c:
        row=c.execute('SELECT status FROM julia_sessions_v739 WHERE id=?',(sid,)).fetchone()
        if not row: raise KeyError('Conversa não encontrada.')
        if row['status'] != 'active': raise ValueError('Esta sessão está encerrada; crie uma nova para continuar.')
        c.execute('INSERT INTO julia_session_messages_v739(session_id,role,content,device,created_at) VALUES(?,?,?,?,?)',(sid,role,content.strip(),device,now))
        c.execute('UPDATE julia_sessions_v739 SET updated_at=?,last_device=? WHERE id=?',(now,device,sid))
    return {'saved':True,'created_at':now}

def save_context(session_id, context, confirmed=False):
    sid=_valid_id(session_id)
    if not confirmed: return {'approval_required':True,'message':'Confirme explicitamente para salvar o resumo contextual.'}
    if not isinstance(context,dict): raise ValueError('O contexto deve ser um objeto JSON.')
    raw=json.dumps(context,ensure_ascii=False)
    if len(raw)>MAX_CONTEXT: raise ValueError('Resumo contextual excede 12.000 caracteres.')
    with connect() as c:
        cur=c.execute('UPDATE julia_sessions_v739 SET context_json=?,updated_at=? WHERE id=?',(raw,_now(),sid))
        if cur.rowcount==0: raise KeyError('Conversa não encontrada.')
    return {'saved':True,'context':context,'scope':'resumo explicitamente confirmado pelo usuário'}

def close_session(session_id, confirmed=False):
    sid=_valid_id(session_id)
    if not confirmed: return {'approval_required':True}
    with connect() as c:
        cur=c.execute("UPDATE julia_sessions_v739 SET status='closed',updated_at=? WHERE id=?",(_now(),sid))
        if cur.rowcount==0: raise KeyError('Conversa não encontrada.')
    return {'closed':True,'id':sid}
