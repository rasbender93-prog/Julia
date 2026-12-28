"""JARVIS 7.6: evidence assessment layer over the existing literature catalog.
Human-reviewed classifications only; never infer clinical efficacy or evidence grade.
"""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from .database import connect

EVIDENCE_LEVELS = {
    'systematic_review': 'Revisão sistemática / meta-análise',
    'human_clinical': 'Estudo clínico em humanos',
    'human_feasibility': 'Estudo de viabilidade em humanos',
    'observational': 'Estudo observacional',
    'animal_preclinical': 'Estudo animal / pré-clínico',
    'bench': 'Bancada / in vitro',
    'review': 'Revisão narrativa / estado da arte',
    'hypothesis': 'Hipótese / proposta conceitual',
    'unclassified': 'Ainda não classificado',
}
STATUSES = {'to_review', 'reviewed', 'excluded'}

def _now(): return datetime.now(timezone.utc).isoformat()

def init_v76():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS v76_evidence_assessments (
            id TEXT PRIMARY KEY, record_id TEXT NOT NULL UNIQUE, evidence_level TEXT NOT NULL,
            population TEXT NOT NULL DEFAULT '', sample_size TEXT NOT NULL DEFAULT '',
            limitations TEXT NOT NULL DEFAULT '', relevance TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'to_review', reviewer_note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')
        db.execute('''CREATE TABLE IF NOT EXISTS v76_research_questions (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, question TEXT NOT NULL,
            domain TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL)''')

def assess_record(record_id: str, evidence_level: str='unclassified', population: str='',
                  sample_size: str='', limitations: str='', relevance: str='',
                  status: str='to_review', reviewer_note: str=''):
    init_v76()
    if evidence_level not in EVIDENCE_LEVELS: raise ValueError('Nível de evidência inválido.')
    if status not in STATUSES: raise ValueError('Status de revisão inválido.')
    if len(record_id)>64 or not record_id: raise ValueError('Identificador bibliográfico inválido.')
    limits=[population,sample_size,limitations,relevance,reviewer_note]
    if any(len(str(x))>4000 for x in limits): raise ValueError('Campo excede 4.000 caracteres.')
    from .academic_research.catalog import get_record
    if not get_record(record_id): raise KeyError('Referência bibliográfica não encontrada.')
    now=_now(); item={'id':str(uuid.uuid4()),'record_id':record_id,'evidence_level':evidence_level,
        'population':population.strip(),'sample_size':sample_size.strip(),'limitations':limitations.strip(),
        'relevance':relevance.strip(),'status':status,'reviewer_note':reviewer_note.strip(),
        'created_at':now,'updated_at':now}
    with connect() as db:
        old=db.execute('SELECT id,created_at FROM v76_evidence_assessments WHERE record_id=?',(record_id,)).fetchone()
        if old: item['id']=old['id']; item['created_at']=old['created_at']
        db.execute('''INSERT INTO v76_evidence_assessments VALUES(?,?,?,?,?,?,?,?,?,?,?)
          ON CONFLICT(record_id) DO UPDATE SET evidence_level=excluded.evidence_level,
          population=excluded.population,sample_size=excluded.sample_size,limitations=excluded.limitations,
          relevance=excluded.relevance,status=excluded.status,reviewer_note=excluded.reviewer_note,
          updated_at=excluded.updated_at''',tuple(item.values()))
    return item

def list_assessments(status: str|None=None, limit: int=100):
    init_v76()
    if status and status not in STATUSES: raise ValueError('Status inválido.')
    with connect() as db:
        if status: rows=db.execute('SELECT * FROM v76_evidence_assessments WHERE status=? ORDER BY updated_at DESC LIMIT ?', (status,max(1,min(int(limit),250)))).fetchall()
        else: rows=db.execute('SELECT * FROM v76_evidence_assessments ORDER BY updated_at DESC LIMIT ?', (max(1,min(int(limit),250)),)).fetchall()
    return [dict(r) for r in rows]

def create_question(title: str, question: str, domain: str='general'):
    init_v76(); title=title.strip(); question=question.strip(); domain=domain.strip().lower()
    if not title or len(title)>180 or not question or len(question)>4000: raise ValueError('Título ou pergunta inválidos.')
    if domain not in {'neuroscience','computing','interfaces','ethics','multimodal','general'}: raise ValueError('Domínio inválido.')
    now=_now(); item={'id':str(uuid.uuid4()),'title':title,'question':question,'domain':domain,'status':'open','created_at':now,'updated_at':now}
    with connect() as db: db.execute('INSERT INTO v76_research_questions VALUES(?,?,?,?,?,?,?)',tuple(item.values()))
    return item

def list_questions(limit: int=100):
    init_v76()
    with connect() as db: rows=db.execute('SELECT * FROM v76_research_questions ORDER BY updated_at DESC LIMIT ?', (max(1,min(int(limit),250)),)).fetchall()
    return [dict(r) for r in rows]

def dashboard_v76():
    init_v76()
    with connect() as db:
        counts={r['status']:r['n'] for r in db.execute('SELECT status,COUNT(*) n FROM v76_evidence_assessments GROUP BY status')}
        q=db.execute("SELECT COUNT(*) n FROM v76_research_questions WHERE status='open'").fetchone()['n']
    from .academic_research.catalog import list_records
    return {'version':'7.6.0','literature_records':len(list_records(limit=250)),
      'assessments':{'to_review':counts.get('to_review',0),'reviewed':counts.get('reviewed',0),'excluded':counts.get('excluded',0)},
      'open_research_questions':q,'evidence_levels':EVIDENCE_LEVELS,
      'methodology_note':'Classificação manual pelo pesquisador; o JARVIS não infere qualidade, eficácia ou causalidade a partir do título/resumo.'}
