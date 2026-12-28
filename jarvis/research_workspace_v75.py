"""JARVIS 7.5: persistent, local-first unified research workspace.
Stores user-authored notes and decisions only; no provider sync or hardware I/O.
"""
from datetime import datetime, timezone
import sqlite3, uuid
from .config import DB_PATH


def _now():
    return datetime.now(timezone.utc).isoformat()


def _connect():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_workspace():
    with _connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS v75_research_notes (
            id TEXT PRIMARY KEY, area TEXT NOT NULL, title TEXT NOT NULL,
            body TEXT NOT NULL, source_url TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL)''')
        c.execute('''CREATE TABLE IF NOT EXISTS v75_decisions (
            id TEXT PRIMARY KEY, area TEXT NOT NULL, title TEXT NOT NULL,
            decision TEXT NOT NULL, rationale TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'open', created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL)''')


def dashboard_snapshot():
    from .provider_ecosystem_v71 import list_connectors
    from .hardware_review_v73 import CRITERIA
    from .bci_lab_v72 import research_dashboard
    from .memory_context import list_memory
    with _connect() as c:
        notes = c.execute('SELECT COUNT(*) n FROM v75_research_notes').fetchone()['n']
        decisions = c.execute("SELECT COUNT(*) n FROM v75_decisions WHERE status='open'").fetchone()['n']
        recent = c.execute('SELECT id,area,title,created_at FROM v75_research_notes ORDER BY created_at DESC LIMIT 5').fetchall()
    memories = list_memory(include_pending=False, limit=100)
    connectors = list_connectors()
    return {
        'version':'7.6.0', 'workspace':'JARVIS Unified Workspace',
        'core':{'single_jarvis':True,'local_first':True,'persistent_store':'SQLite'},
        'modules':[
            {'id':'conversation','stage':'7.0','status':'active','description':'Memória aprovada e adaptação conversacional'},
            {'id':'connectors','stage':'7.1','status':'registry_only','description':'Provedores catalogados; APIs ao vivo desativadas'},
            {'id':'bci_lab','stage':'7.2','status':'synthetic_only','description':'Sinais sintéticos e características matemáticas'},
            {'id':'hardware_review','stage':'7.3','status':'documentary_only','description':f'Avaliação documental; {len(CRITERIA)} critérios'},
            {'id':'multimodal','stage':'7.4','status':'supervised_only','description':'Sessões iniciadas pelo usuário, sem captura contínua'},
            {'id':'workspace','stage':'7.5','status':'active','description':'Notas, decisões e painel unificado local'},
            {'id':'research_intelligence','stage':'7.6','status':'active','description':'Busca bibliográfica, avaliação humana de evidências e exportação RIS/BibTeX'}],
        'metrics':{'approved_memories':len(memories),'registered_connectors':len(connectors),
                   'research_notes':notes,'open_decisions':decisions},
        'recent_notes':[dict(x) for x in recent],
        'safety':{'continuous_microphone':False,'continuous_camera':False,
                  'neural_hardware_io':False,'neural_stimulation':False,
                  'external_history_sync':False},
        'bci_demo':research_dashboard()['features']
    }


def save_note(area: str, title: str, body: str, source_url: str = ''):
    allowed={'neuroscience','computing','interfaces','ethics','multimodal','general'}
    area=(area or 'general').strip().lower()
    title=(title or '').strip(); body=(body or '').strip(); source_url=(source_url or '').strip()
    if area not in allowed: raise ValueError('Área de pesquisa inválida.')
    if not title or len(title)>180 or not body or len(body)>12000 or len(source_url)>1000:
        raise ValueError('Título, conteúdo ou referência inválidos.')
    item={'id':str(uuid.uuid4()),'area':area,'title':title,'body':body,'source_url':source_url,'created_at':_now()}
    with _connect() as c:
        c.execute('INSERT INTO v75_research_notes VALUES(?,?,?,?,?,?)',tuple(item.values()))
    return item


def list_notes(limit=50):
    with _connect() as c:
        rows=c.execute('SELECT * FROM v75_research_notes ORDER BY created_at DESC LIMIT ?',
                       (max(1,min(int(limit),100)),)).fetchall()
    return [dict(x) for x in rows]


def save_decision(area: str, title: str, decision: str, rationale: str = ''):
    allowed={'conversation','connectors','bci','hardware','multimodal','general'}
    area=(area or 'general').strip().lower(); title=(title or '').strip()
    decision=(decision or '').strip(); rationale=(rationale or '').strip()
    if area not in allowed: raise ValueError('Área de decisão inválida.')
    if not title or len(title)>180 or not decision or len(decision)>4000 or len(rationale)>4000:
        raise ValueError('Título ou decisão inválidos.')
    now=_now(); item={'id':str(uuid.uuid4()),'area':area,'title':title,'decision':decision,
                     'rationale':rationale,'status':'open','created_at':now,'updated_at':now}
    with _connect() as c:
        c.execute('INSERT INTO v75_decisions VALUES(?,?,?,?,?,?,?,?)',tuple(item.values()))
    return item


def list_decisions(limit=50):
    with _connect() as c:
        rows=c.execute('SELECT * FROM v75_decisions ORDER BY updated_at DESC LIMIT ?',
                       (max(1,min(int(limit),100)),)).fetchall()
    return [dict(x) for x in rows]
