"""JARVIS 7.14 — multiple sequence alignment and conservation analysis.

Educational analysis of already-aligned, user-supplied FASTA records. No sequence
is sent to remote services or persisted; only aggregate metrics and SHA-256 hashes
are retained when the user explicitly saves a run.
"""
from __future__ import annotations
import hashlib, json, math, uuid
from datetime import datetime, timezone
from Bio import SeqIO
from Bio.Align import MultipleSeqAlignment
from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord
from io import StringIO
from .database import connect

MAX_RECORDS = 20
MAX_COLUMNS = 2500
MIN_RECORDS = 3
ALLOWED = set("ACGTRYSWKMBDHVN-") | set("ABCDEFGHIKLMNPQRSTVWXYZJUO*")


def init_v714():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v714_msa_runs (
            id TEXT PRIMARY KEY, record_count INTEGER NOT NULL,
            alignment_length INTEGER NOT NULL, mean_conservation REAL NOT NULL,
            consensus_sha256 TEXT NOT NULL, input_hashes_json TEXT NOT NULL,
            metrics_json TEXT NOT NULL, created_at TEXT NOT NULL)""")


def status():
    return {"available": True, "method": "Biopython MultipleSeqAlignment + column statistics",
            "minimum_records": MIN_RECORDS, "maximum_records": MAX_RECORDS,
            "maximum_alignment_columns": MAX_COLUMNS,
            "requires_pre_aligned_sequences": True,
            "remote_transfer": False, "sequence_persistence": False}


def analyze_multiple_alignment(fasta_text: str) -> dict:
    if not isinstance(fasta_text, str) or not fasta_text.strip():
        raise ValueError("Forneça registros FASTA alinhados.")
    if len(fasta_text) > 100_000:
        raise ValueError("O conteúdo FASTA excede 100 KB.")
    try:
        records = list(SeqIO.parse(StringIO(fasta_text), "fasta"))
    except Exception as exc:
        raise ValueError("FASTA inválido ou sem registros reconhecíveis.") from exc
    if not records:
        raise ValueError("FASTA inválido ou sem registros reconhecíveis.")
    if not MIN_RECORDS <= len(records) <= MAX_RECORDS:
        raise ValueError(f"Informe entre {MIN_RECORDS} e {MAX_RECORDS} registros.")
    lengths = {len(r.seq) for r in records}
    if len(lengths) != 1:
        raise ValueError("As sequências precisam estar previamente alinhadas e ter o mesmo comprimento.")
    width = lengths.pop()
    if width < 1 or width > MAX_COLUMNS:
        raise ValueError(f"O alinhamento deve ter entre 1 e {MAX_COLUMNS} colunas.")
    seqs = [str(r.seq).upper() for r in records]
    for idx, seq in enumerate(seqs, 1):
        if not seq or not set(seq) <= ALLOWED:
            raise ValueError(f"Registro {idx} contém símbolos não reconhecidos.")
    # Build the Biopython alignment object explicitly; input is an existing MSA,
    # not a request to infer/construct an evolutionary alignment.
    msa = MultipleSeqAlignment([SeqRecord(Seq(s), id=(r.id or f"seq_{i+1}"))
                                for i, (s, r) in enumerate(zip(seqs, records))])
    columns = []
    consensus = []
    for col_idx in range(msa.get_alignment_length()):
        chars = [str(rec.seq)[col_idx] for rec in msa if str(rec.seq)[col_idx] != "-"]
        if not chars:
            columns.append({"position": col_idx + 1, "consensus": "-", "conservation": 0.0,
                            "entropy_bits": 0.0, "gap_fraction": 1.0, "counts": {}})
            consensus.append("-")
            continue
        counts = {}
        for char in chars: counts[char] = counts.get(char, 0) + 1
        top_count = max(counts.values())
        top = sorted(k for k, v in counts.items() if v == top_count)[0]
        probs = [v / len(chars) for v in counts.values()]
        entropy = -sum(p * math.log2(p) for p in probs)
        gap_fraction = (len(msa) - len(chars)) / len(msa)
        conservation = top_count / len(chars)
        consensus.append(top)
        columns.append({"position": col_idx + 1, "consensus": top,
                        "conservation": round(conservation, 6),
                        "entropy_bits": round(entropy, 6),
                        "gap_fraction": round(gap_fraction, 6), "counts": counts})
    mean_cons = sum(c["conservation"] for c in columns) / len(columns)
    mean_entropy = sum(c["entropy_bits"] for c in columns) / len(columns)
    hashes = [hashlib.sha256(s.encode()).hexdigest() for s in seqs]
    consensus_text = "".join(consensus)
    return {"record_count": len(msa), "alignment_length": width,
            "record_ids": [r.id for r in records], "consensus": consensus_text,
            "mean_conservation": round(mean_cons, 6),
            "mean_entropy_bits": round(mean_entropy, 6),
            "columns": columns, "input_sha256": hashes,
            "consensus_sha256": hashlib.sha256(consensus_text.encode()).hexdigest(),
            "notice": "Análise descritiva de um alinhamento fornecido. Conservação não demonstra função, ancestralidade, causalidade ou relevância clínica; não é inferência filogenética."}


def save_msa_metrics(result: dict):
    init_v714(); rid = str(uuid.uuid4())
    created = datetime.now(timezone.utc).isoformat()
    metrics = {k: result[k] for k in ("record_count", "alignment_length", "mean_conservation",
               "mean_entropy_bits", "columns", "record_ids")}
    with connect() as db:
        db.execute("INSERT INTO v714_msa_runs VALUES(?,?,?,?,?,?,?,?)",
          (rid, result["record_count"], result["alignment_length"], result["mean_conservation"],
           result["consensus_sha256"], json.dumps(result["input_sha256"]),
           json.dumps(metrics, ensure_ascii=False), created))
    return {"id": rid, "created_at": created, "sequence_data_stored": False,
            "input_sha256": result["input_sha256"], "consensus_sha256": result["consensus_sha256"]}


def list_msa_runs(limit: int = 30):
    init_v714(); limit = max(1, min(int(limit), 100))
    with connect() as db:
        rows = db.execute("SELECT * FROM v714_msa_runs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    out = []
    for row in rows:
        item = dict(row); item["input_sha256"] = json.loads(item.pop("input_hashes_json"))
        item["metrics"] = json.loads(item.pop("metrics_json")); out.append(item)
    return out
