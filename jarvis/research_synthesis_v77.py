"""JARVIS 7.7 — auditable, source-bound synthesis drafts.
No generative claims: summaries are structured from catalog metadata and human assessments.
"""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from .database import connect
from .academic_research.catalog import get_record, list_records


def _now(): return datetime.now(timezone.utc).isoformat()


def init_v77():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS v77_synthesis_drafts (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, research_question TEXT NOT NULL,
            record_ids TEXT NOT NULL, synthesis_json TEXT NOT NULL, status TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')


def build_synthesis(title: str, research_question: str, record_ids: list[str]):
    init_v77()
    title=(title or '').strip(); research_question=(research_question or '').strip()
    if not title or len(title)>180 or not research_question or len(research_question)>4000:
        raise ValueError('Título ou pergunta de pesquisa inválidos.')
    if not isinstance(record_ids, list) or not 1 <= len(record_ids) <= 50:
        raise ValueError('Selecione entre 1 e 50 referências.')
    if len(set(record_ids)) != len(record_ids) or any(not isinstance(x,str) or len(x)>64 for x in record_ids):
        raise ValueError('Lista de referências inválida ou duplicada.')
    from .research_intelligence_v76 import list_assessments
    assessments={x['record_id']:x for x in list_assessments(limit=250)}
    items=[]
    for rid in record_ids:
        rec=get_record(rid)
        if not rec: raise KeyError(f'Referência não encontrada: {rid}')
        assessment=assessments.get(rid)
        items.append({
            'record_id':rid,'title':rec['title'],'doi':rec.get('doi'),'year':rec.get('year'),
            'venue':rec.get('venue'),'authors':rec.get('authors',[]),'url':rec.get('url'),
            'abstract_available':bool(rec.get('abstract')),
            'abstract_excerpt':(rec.get('abstract') or '')[:5000],
            'provider':(rec.get('provenance') or {}).get('provider'),
            'evidence_assessment':assessment,
            'review_status':(assessment or {}).get('status','not_assessed')
        })
    synthesis={
        'method':'source_bound_structured_synthesis_v1',
        'research_question':research_question,
        'included_records':items,
        'coverage':{'total':len(items),'with_abstract':sum(x['abstract_available'] for x in items),
                    'without_abstract':[x['record_id'] for x in items if not x['abstract_available']],
                    'human_reviewed':sum(x['review_status']=='reviewed' for x in items)},
        'limitations':['Este documento organiza metadados, resumos disponíveis e avaliações humanas; não é uma meta-análise.',
          'Não infere causalidade, eficácia, risco ou qualidade metodológica automaticamente.',
          'Resumos ausentes ou incompletos exigem consulta ao texto integral autorizado.',
          'Verifique DOI, versão, população, métodos e conflitos de interesse antes de citar.'],
        'created_at':_now()
    }
    now=_now(); item={'id':str(uuid.uuid4()),'title':title,'research_question':research_question,
      'record_ids':record_ids,'synthesis':synthesis,'status':'draft','created_at':now,'updated_at':now}
    with connect() as db:
        db.execute('INSERT INTO v77_synthesis_drafts VALUES(?,?,?,?,?,?,?,?)',
          (item['id'],title,research_question,json.dumps(record_ids),json.dumps(synthesis,ensure_ascii=False),
           'draft',now,now))
    return item


def list_syntheses(limit: int=50):
    init_v77(); limit=max(1,min(int(limit),100))
    with connect() as db:
        rows=db.execute('SELECT * FROM v77_synthesis_drafts ORDER BY updated_at DESC LIMIT ?', (limit,)).fetchall()
    return [{'id':r['id'],'title':r['title'],'research_question':r['research_question'],
      'record_ids':json.loads(r['record_ids']),'synthesis':json.loads(r['synthesis_json']),
      'status':r['status'],'created_at':r['created_at'],'updated_at':r['updated_at']} for r in rows]


def get_synthesis(synthesis_id: str):
    for item in list_syntheses(100):
        if item['id']==synthesis_id: return item
    return None
