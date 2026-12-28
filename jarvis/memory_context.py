"""JARVIS 6.8: user-controlled local contextual memory (SQLite FTS5)."""
import json
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from .config import DB_PATH


def _connect():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def _now():
    return datetime.now(timezone.utc).isoformat()


def init_memory():
    with _connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS memory_items(
            id TEXT PRIMARY KEY, scope TEXT NOT NULL CHECK(scope IN ('project','preference','knowledge')),
            title TEXT NOT NULL, content TEXT NOT NULL, source TEXT NOT NULL DEFAULT '',
            approved INTEGER NOT NULL DEFAULT 0 CHECK(approved IN (0,1)),
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')
        c.execute('''CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
            memory_id UNINDEXED, title, content, tokenize='unicode61')''')
        c.execute('''CREATE TABLE IF NOT EXISTS memory_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT, memory_id TEXT NOT NULL,
            event TEXT NOT NULL, created_at TEXT NOT NULL)''')


def propose_memory(scope, title, content, source=''):
    if scope not in {'project','preference','knowledge'}:
        raise ValueError('Escopo de memória inválido.')
    title, content = title.strip(), content.strip()
    if not title or not content or len(title) > 180 or len(content) > 12000:
        raise ValueError('Título ou conteúdo vazio ou acima do limite.')
    mid, now = str(uuid.uuid4()), _now()
    with _connect() as c:
        c.execute('INSERT INTO memory_items VALUES(?,?,?,?,?,?,?,?)',
                  (mid, scope, title, content, source[:500], 0, now, now))
        c.execute('INSERT INTO memory_events(memory_id,event,created_at) VALUES(?,?,?)', (mid,'proposed',now))
    return {'id':mid,'scope':scope,'title':title,'approved':False,'status':'pending_review'}


def approve_memory(memory_id):
    now = _now()
    with _connect() as c:
        row = c.execute('SELECT * FROM memory_items WHERE id=?',(memory_id,)).fetchone()
        if not row: return None
        c.execute('UPDATE memory_items SET approved=1,updated_at=? WHERE id=?',(now,memory_id))
        c.execute('DELETE FROM memory_fts WHERE memory_id=?',(memory_id,))
        c.execute('INSERT INTO memory_fts(memory_id,title,content) VALUES(?,?,?)',(memory_id,row['title'],row['content']))
        c.execute('INSERT INTO memory_events(memory_id,event,created_at) VALUES(?,?,?)',(memory_id,'approved',now))
    return {'id':memory_id,'approved':True}


def search_memory(query, scope=None, limit=10):
    query = query.strip()
    if not query: raise ValueError('Informe um termo para busca.')
    limit = max(1,min(int(limit),30))
    # Quote user terms to prevent FTS operators from changing query semantics.
    terms = re.findall(r'[\wÀ-ÿ-]+', query)
    if not terms: return []
    fts = ' AND '.join('"'+t.replace('"','')+'"' for t in terms[:12])
    with _connect() as c:
        sql = '''SELECT m.id,m.scope,m.title,m.content,m.source,m.created_at
                 FROM memory_fts f JOIN memory_items m ON m.id=f.memory_id
                 WHERE memory_fts MATCH ? AND m.approved=1'''
        args = [fts]
        if scope:
            if scope not in {'project','preference','knowledge'}: raise ValueError('Escopo inválido.')
            sql += ' AND m.scope=?'; args.append(scope)
        sql += ' ORDER BY rank LIMIT ?'; args.append(limit)
        rows = c.execute(sql,args).fetchall()
    return [dict(r) for r in rows]


def list_memory(include_pending=False, limit=50):
    with _connect() as c:
        rows = c.execute('SELECT id,scope,title,source,approved,created_at,updated_at FROM memory_items '
                         + ('' if include_pending else 'WHERE approved=1 ') + 'ORDER BY updated_at DESC LIMIT ?',
                         (max(1,min(int(limit),100)),)).fetchall()
    return [dict(r) for r in rows]


def delete_memory(memory_id):
    now = _now()
    with _connect() as c:
        row = c.execute('SELECT id FROM memory_items WHERE id=?',(memory_id,)).fetchone()
        if not row: return False
        c.execute('DELETE FROM memory_fts WHERE memory_id=?',(memory_id,))
        c.execute('DELETE FROM memory_items WHERE id=?',(memory_id,))
        c.execute('INSERT INTO memory_events(memory_id,event,created_at) VALUES(?,?,?)',(memory_id,'deleted',now))
    return True
