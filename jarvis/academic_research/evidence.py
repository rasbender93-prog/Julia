"""Structured, auditable extraction of evidence; no fabricated or inferred values."""
from __future__ import annotations
import json, uuid
from ..database import connect
from .systematic_review import _now

FIELDS={"study_design","population","sample_size","intervention","comparator","outcomes","follow_up","effect_estimate","limitations","funding"}

def ensure_tables():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS evidence_extractions(
          id TEXT PRIMARY KEY, protocol_id TEXT NOT NULL, record_id TEXT NOT NULL,
          extractor TEXT NOT NULL, fields_json TEXT NOT NULL, source_locator TEXT NOT NULL,
          confidence TEXT NOT NULL, notes TEXT NOT NULL, created_at TEXT NOT NULL)""")

def save_extraction(protocol_id, record_id, extractor, fields, source_locator, confidence="not_assessed", notes=""):
    ensure_tables()
    if not extractor or len(extractor.strip())<2: raise ValueError("Identifique quem realizou a extração.")
    if confidence not in {"not_assessed","high","moderate","low"}: raise ValueError("Nível de confiança inválido.")
    if not isinstance(fields,dict) or not fields: raise ValueError("Informe ao menos um campo extraído.")
    unknown=set(fields)-FIELDS
    if unknown: raise ValueError("Campos não reconhecidos: "+", ".join(sorted(unknown)))
    if not source_locator or len(source_locator.strip())<2: raise ValueError("Informe página, tabela, seção ou outro localizador da fonte.")
    with connect() as db:
        if not db.execute("SELECT 1 FROM review_protocols WHERE id=?",(protocol_id,)).fetchone():
            raise KeyError("Protocolo não encontrado.")
        if not db.execute("SELECT 1 FROM research_records WHERE id=?",(record_id,)).fetchone():
            raise KeyError("Referência não encontrada.")
        eid=str(uuid.uuid4())
        db.execute("INSERT INTO evidence_extractions VALUES(?,?,?,?,?,?,?,?,?)",
          (eid,protocol_id,record_id,extractor,json.dumps(fields,ensure_ascii=False),source_locator[:300],confidence,notes[:3000],_now()))
    return get_extraction(eid)

def get_extraction(extraction_id):
    ensure_tables()
    with connect() as db: r=db.execute("SELECT * FROM evidence_extractions WHERE id=?",(extraction_id,)).fetchone()
    if not r: return None
    return {"id":r["id"],"protocol_id":r["protocol_id"],"record_id":r["record_id"],"extractor":r["extractor"],
      "fields":json.loads(r["fields_json"]),"source_locator":r["source_locator"],"confidence":r["confidence"],
      "notes":r["notes"],"created_at":r["created_at"]}

def list_extractions(protocol_id, record_id=None):
    ensure_tables()
    with connect() as db:
        if record_id: ids=[x["id"] for x in db.execute("SELECT id FROM evidence_extractions WHERE protocol_id=? AND record_id=? ORDER BY created_at",(protocol_id,record_id)).fetchall()]
        else: ids=[x["id"] for x in db.execute("SELECT id FROM evidence_extractions WHERE protocol_id=? ORDER BY created_at",(protocol_id,)).fetchall()]
    return [get_extraction(x) for x in ids]
