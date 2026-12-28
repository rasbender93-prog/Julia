"""JARVIS 7.12 — educational bioinformatics workspace using Biopython.

Processes user-supplied FASTA/GenBank records locally. It reports descriptive
sequence statistics only; it does not predict pathogenicity, function, phenotype,
or provide wet-lab/sequence-engineering workflows.
"""
from __future__ import annotations
import hashlib, json, uuid
from datetime import datetime, timezone
from io import StringIO
from .database import connect

MAX_INPUT_CHARS = 1_000_000
MAX_RECORDS = 50
MAX_SEQUENCE_LENGTH = 2_000_000
DNA_IUPAC = set("ACGTRYSWKMBDHVN")
RNA_IUPAC = set("ACGURYSWKMBDHVN")

try:
    from Bio import SeqIO
    BIOPYTHON_AVAILABLE = True
    BIOPYTHON_VERSION = __import__("Bio").__version__
except Exception:  # optional dependency; API reports a clear status
    SeqIO = None
    BIOPYTHON_AVAILABLE = False
    BIOPYTHON_VERSION = None


def init_v712():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v712_bio_records (
            id TEXT PRIMARY KEY, record_id TEXT NOT NULL, description TEXT NOT NULL,
            file_format TEXT NOT NULL, sequence_type TEXT NOT NULL,
            sequence_length INTEGER NOT NULL, gc_percent REAL,
            ambiguous_count INTEGER NOT NULL, sequence_sha256 TEXT NOT NULL,
            graph_node_id TEXT, metadata_json TEXT NOT NULL, created_at TEXT NOT NULL
        )""")


def status():
    return {"available": BIOPYTHON_AVAILABLE, "version": BIOPYTHON_VERSION,
            "supported_formats": ["fasta", "genbank"] if BIOPYTHON_AVAILABLE else [],
            "processing": "local_user_supplied_records_only",
            "notice": "Estatísticas descritivas; sem inferência de função, patogenicidade ou fenótipo."}


def _summarize(record, fmt: str):
    seq = str(record.seq).upper().replace(" ", "").replace("\n", "")
    if not seq:
        raise ValueError("Registro com sequência vazia.")
    if len(seq) > MAX_SEQUENCE_LENGTH:
        raise ValueError("Sequência excede o limite de 2 milhões de caracteres.")
    dna = set(seq) <= DNA_IUPAC
    rna = set(seq) <= RNA_IUPAC
    kind = "DNA" if dna else ("RNA" if rna else "protein_or_other")
    gc = None
    ambiguous = 0
    if dna or rna:
        canonical = sum(seq.count(x) for x in ("A", "C", "G", "T" if dna else "U"))
        gc_count = seq.count("G") + seq.count("C")
        gc = round((gc_count / canonical) * 100, 4) if canonical else None
        allowed = DNA_IUPAC if dna else RNA_IUPAC
        ambiguous = sum(1 for c in seq if c not in ("A", "C", "G", "T" if dna else "U"))
    else:
        ambiguous = sum(1 for c in seq if not c.isalpha() or c in "X*?")
    digest = hashlib.sha256(seq.encode("ascii", errors="replace")).hexdigest()
    annotations = getattr(record, "annotations", {}) or {}
    return {
        "record_id": str(record.id)[:240], "description": str(record.description)[:1000],
        "file_format": fmt, "sequence_type": kind, "sequence_length": len(seq),
        "gc_percent": gc, "ambiguous_count": ambiguous, "sequence_sha256": digest,
        "metadata": {"molecule_type": str(annotations.get("molecule_type", ""))[:80],
                     "topology": str(annotations.get("topology", ""))[:80],
                     "source": "user_supplied", "sequence_stored": False}
    }


def analyze_text(sequence_text: str, file_format: str = "fasta"):
    if not BIOPYTHON_AVAILABLE:
        raise RuntimeError("Biopython não está instalado. Instale as dependências da versão 7.12.")
    if not isinstance(sequence_text, str) or not sequence_text.strip():
        raise ValueError("Forneça um arquivo FASTA ou GenBank em texto.")
    if len(sequence_text) > MAX_INPUT_CHARS:
        raise ValueError("Entrada excede o limite de 1 MB.")
    fmt = (file_format or "").strip().lower()
    if fmt not in {"fasta", "genbank"}:
        raise ValueError("Formato permitido: fasta ou genbank.")
    try:
        records = list(SeqIO.parse(StringIO(sequence_text), fmt))
    except Exception as exc:
        raise ValueError(f"Não foi possível interpretar o formato {fmt}: {exc}") from exc
    if not records:
        raise ValueError("Nenhum registro válido encontrado.")
    if len(records) > MAX_RECORDS:
        raise ValueError("Limite de 50 registros por análise.")
    summaries = [_summarize(rec, fmt) for rec in records]
    return {"records": summaries, "count": len(summaries), "format": fmt,
            "biopython_version": BIOPYTHON_VERSION,
            "notice": "Descrição computacional de sequências fornecidas pelo usuário; não determina função biológica, risco, diagnóstico ou patogenicidade."}


def save_analysis(analysis: dict):
    init_v712(); saved=[]
    from .knowledge_graph_v78 import add_node
    for item in analysis.get("records", []):
        rid = str(uuid.uuid4())
        label = f"Sequência {item['record_id']} ({item['sequence_sha256'][:12]})"
        graph_node = add_node("reference", label,
            "Registro bioinformático descritivo; sequência original não armazenada.",
            {**item["metadata"], "format": item["file_format"], "sequence_type": item["sequence_type"],
             "sequence_length": item["sequence_length"], "gc_percent": item["gc_percent"],
             "sequence_sha256": item["sequence_sha256"], "origin": "JARVIS_7_12"})
        created = datetime.now(timezone.utc).isoformat()
        payload = {k:v for k,v in item.items() if k != "metadata"}
        with connect() as db:
            db.execute("INSERT INTO v712_bio_records VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                (rid,item["record_id"],item["description"],item["file_format"],item["sequence_type"],
                 item["sequence_length"],item["gc_percent"],item["ambiguous_count"],item["sequence_sha256"],
                 graph_node["id"],json.dumps(payload,ensure_ascii=False),created))
        saved.append({"id":rid,"graph_node_id":graph_node["id"],**payload,"created_at":created})
    return {"records":saved,"count":len(saved),"stored_sequence":False}


def list_records(limit: int = 50):
    init_v712(); limit=max(1,min(int(limit),200))
    with connect() as db:
        rows=db.execute("SELECT * FROM v712_bio_records ORDER BY created_at DESC LIMIT ?",(limit,)).fetchall()
    out=[]
    for row in rows:
        item=dict(row); item["metadata"]=json.loads(item.pop("metadata_json")); out.append(item)
    return out
