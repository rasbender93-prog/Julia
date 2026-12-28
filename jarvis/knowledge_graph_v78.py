"""JARVIS 7.8 — local, auditable knowledge graph for research records.
Edges are explicit assertions with provenance; no semantic facts are inferred automatically.
"""
from __future__ import annotations
import json, uuid
from datetime import datetime, timezone
from .database import connect
from .academic_research.catalog import get_record, list_records

ALLOWED_TYPES={'concept','research_question','hypothesis','decision','synthesis','reference'}
ALLOWED_RELATIONS={'related_to','supports','contradicts','derived_from','addresses','cites'}

def _now(): return datetime.now(timezone.utc).isoformat()

def init_v78():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS v78_graph_nodes(
          id TEXT PRIMARY KEY, node_type TEXT NOT NULL, label TEXT NOT NULL,
          description TEXT NOT NULL, metadata_json TEXT NOT NULL, created_at TEXT NOT NULL,
          UNIQUE(node_type,label))''')
        db.execute('''CREATE TABLE IF NOT EXISTS v78_graph_edges(
          id TEXT PRIMARY KEY, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
          relation TEXT NOT NULL, rationale TEXT NOT NULL, provenance TEXT NOT NULL,
          created_at TEXT NOT NULL, UNIQUE(source_id,target_id,relation),
          FOREIGN KEY(source_id) REFERENCES v78_graph_nodes(id),
          FOREIGN KEY(target_id) REFERENCES v78_graph_nodes(id))''')

def add_node(node_type:str,label:str,description:str='',metadata:dict|None=None):
    init_v78(); node_type=(node_type or '').strip(); label=(label or '').strip(); description=(description or '').strip()
    if node_type not in ALLOWED_TYPES: raise ValueError('Tipo de nó não permitido.')
    if not label or len(label)>220 or len(description)>4000: raise ValueError('Rótulo ou descrição inválidos.')
    if metadata is not None and not isinstance(metadata,dict): raise ValueError('Metadados devem ser um objeto.')
    with connect() as db:
        row=db.execute('SELECT * FROM v78_graph_nodes WHERE node_type=? AND label=?',(node_type,label)).fetchone()
        if row: return _node(row)
        item={'id':str(uuid.uuid4()),'node_type':node_type,'label':label,'description':description,
              'metadata':metadata or {},'created_at':_now()}
        db.execute('INSERT INTO v78_graph_nodes VALUES(?,?,?,?,?,?)',(item['id'],node_type,label,description,json.dumps(item['metadata'],ensure_ascii=False),item['created_at']))
    return item

def _node(r): return {'id':r['id'],'node_type':r['node_type'],'label':r['label'],'description':r['description'],'metadata':json.loads(r['metadata_json']),'created_at':r['created_at']}

def add_edge(source_id:str,target_id:str,relation:str,rationale:str='',provenance:str='user_reviewed'):
    init_v78(); relation=(relation or '').strip(); rationale=(rationale or '').strip(); provenance=(provenance or '').strip()
    if relation not in ALLOWED_RELATIONS: raise ValueError('Relação não permitida.')
    if source_id==target_id: raise ValueError('Não são permitidas relações de um nó consigo mesmo.')
    if len(rationale)>2000 or not provenance or len(provenance)>300: raise ValueError('Justificativa ou proveniência inválida.')
    with connect() as db:
        for nid in (source_id,target_id):
            if not db.execute('SELECT 1 FROM v78_graph_nodes WHERE id=?',(nid,)).fetchone(): raise KeyError('Nó não encontrado: '+nid)
        row=db.execute('SELECT * FROM v78_graph_edges WHERE source_id=? AND target_id=? AND relation=?',(source_id,target_id,relation)).fetchone()
        if row: return _edge(row)
        item={'id':str(uuid.uuid4()),'source_id':source_id,'target_id':target_id,'relation':relation,'rationale':rationale,'provenance':provenance,'created_at':_now()}
        db.execute('INSERT INTO v78_graph_edges VALUES(?,?,?,?,?,?,?)',tuple(item.values()))
    return item

def _edge(r): return dict(r)

def graph_snapshot(limit:int=500):
    init_v78(); limit=max(1,min(int(limit),1000))
    # Synchronize source records as reference nodes; do not invent concept links.
    for rec in list_records(limit=limit):
        rid=rec.get('id')
        if rid:
            add_node('reference',rid,rec.get('title') or 'Referência sem título',{'doi':rec.get('doi'),'pmid':rec.get('pmid'),'url':rec.get('url'),'source':'bibliographic_catalog'})
    with connect() as db:
        ns=db.execute('SELECT * FROM v78_graph_nodes ORDER BY node_type,label LIMIT ?',(limit,)).fetchall()
        es=db.execute('SELECT * FROM v78_graph_edges ORDER BY created_at DESC LIMIT ?',(limit*2,)).fetchall()
    return {'nodes':[_node(r) for r in ns],'edges':[_edge(r) for r in es],
            'counts':{'nodes':len(ns),'edges':len(es)},
            'notice':'Relações são explícitas e revisáveis; ausência de aresta não significa ausência de relação científica.'}

def graph_search(query:str,limit:int=50):
    init_v78(); q=(query or '').strip()
    if len(q)<2 or len(q)>220: raise ValueError('A busca deve ter entre 2 e 220 caracteres.')
    limit=max(1,min(int(limit),100))
    with connect() as db:
        rows=db.execute('SELECT * FROM v78_graph_nodes WHERE label LIKE ? OR description LIKE ? ORDER BY label LIMIT ?',('%'+q+'%','%'+q+'%',limit)).fetchall()
    return [_node(r) for r in rows]
