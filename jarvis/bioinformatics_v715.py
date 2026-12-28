"""JARVIS 7.15 — descriptive protein sequence analysis with Biopython.

This module calculates theoretical physicochemical descriptors for a single
user-supplied protein sequence. It does not infer function, pathogenicity,
clinical significance, binding, structure, or design proteins.
Raw sequences are analyzed in memory and never persisted or transmitted.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from io import StringIO

from Bio import SeqIO
from Bio.SeqUtils.ProtParam import ProteinAnalysis

from .database import connect

MAX_SEQUENCE_LENGTH = 5000
MAX_INPUT_LENGTH = 12000
CANONICAL_AA = set("ACDEFGHIKLMNPQRSTVWY")


def init_v715() -> None:
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS v715_protein_analyses (
            id TEXT PRIMARY KEY,
            record_id TEXT NOT NULL,
            sequence_length INTEGER NOT NULL,
            sequence_sha256 TEXT NOT NULL,
            molecular_weight REAL NOT NULL,
            isoelectric_point REAL NOT NULL,
            gravy REAL NOT NULL,
            instability_index REAL NOT NULL,
            metrics_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")


def status() -> dict:
    return {
        "available": True,
        "engine": "Biopython ProteinAnalysis",
        "max_sequence_length": MAX_SEQUENCE_LENGTH,
        "accepted_residues": "20 aminoácidos canônicos de uma letra",
        "raw_sequence_persisted": False,
        "remote_transfer": False,
        "descriptive_only": True,
    }


def _extract_sequence(text: str) -> tuple[str, str]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Informe uma sequência proteica ou um registro FASTA.")
    if len(text) > MAX_INPUT_LENGTH:
        raise ValueError(f"A entrada excede {MAX_INPUT_LENGTH} caracteres.")
    raw = text.strip()
    record_id = "user_sequence"
    if raw.startswith(">"):
        try:
            records = list(SeqIO.parse(StringIO(raw), "fasta"))
        except Exception as exc:
            raise ValueError("Registro FASTA inválido.") from exc
        if len(records) != 1:
            raise ValueError("Forneça exatamente um registro FASTA por análise.")
        record_id = (records[0].id or record_id)[:120]
        seq = str(records[0].seq)
    else:
        seq = re.sub(r"\s+", "", raw)
    seq = seq.upper()
    if not seq:
        raise ValueError("A sequência está vazia.")
    if len(seq) > MAX_SEQUENCE_LENGTH:
        raise ValueError(f"A sequência excede {MAX_SEQUENCE_LENGTH} aminoácidos.")
    invalid = sorted(set(seq) - CANONICAL_AA)
    if invalid:
        raise ValueError("Caracteres não aceitos: " + ", ".join(invalid) + ". Use apenas os 20 aminoácidos canônicos; símbolos ambíguos como X, B e Z não são calculados.")
    return seq, record_id


def analyze_protein(text: str) -> dict:
    sequence, record_id = _extract_sequence(text)
    analysis = ProteinAnalysis(sequence)
    aa_percent = analysis.amino_acids_percent
    composition = {aa: round(float(aa_percent.get(aa, 0.0)), 4)
                   for aa in sorted(CANONICAL_AA)}
    helix, turn, sheet = analysis.secondary_structure_fraction()
    result = {
        "record_id": record_id,
        "sequence_length": len(sequence),
        "sequence_sha256": hashlib.sha256(sequence.encode("ascii")).hexdigest(),
        "molecular_weight_da": round(float(analysis.molecular_weight()), 4),
        "theoretical_isoelectric_point": round(float(analysis.isoelectric_point()), 4),
        "aromaticity": round(float(analysis.aromaticity()), 6),
        "instability_index": round(float(analysis.instability_index()), 4),
        "gravy": round(float(analysis.gravy()), 6),
        "secondary_structure_fraction": {
            "helix_propensity": round(float(helix), 6),
            "turn_propensity": round(float(turn), 6),
            "sheet_propensity": round(float(sheet), 6),
        },
        "amino_acid_composition_percent": composition,
        "notice": (
            "Descritores teóricos calculados a partir da sequência. Não predizem, isoladamente, "
            "estrutura tridimensional, função, estabilidade experimental, localização, interação, "
            "patogenicidade ou relevância clínica. As frações de estrutura secundária são "
            "propensões empíricas, não uma estrutura prevista."
        ),
    }
    return result


def save_protein_metrics(result: dict) -> dict:
    init_v715()
    analysis_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    metrics = {key: value for key, value in result.items()
               if key not in {"notice", "sequence_sha256", "record_id"}}
    with connect() as db:
        db.execute(
            "INSERT INTO v715_protein_analyses VALUES(?,?,?,?,?,?,?,?,?,?)",
            (analysis_id, result["record_id"], result["sequence_length"],
             result["sequence_sha256"], result["molecular_weight_da"],
             result["theoretical_isoelectric_point"], result["gravy"],
             result["instability_index"], json.dumps(metrics, ensure_ascii=False), created_at),
        )
    return {"id": analysis_id, "created_at": created_at,
            "sequence_persisted": False, "sequence_sha256": result["sequence_sha256"]}


def list_protein_analyses(limit: int = 30) -> list[dict]:
    init_v715()
    limit = max(1, min(int(limit), 100))
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM v715_protein_analyses ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    output = []
    for row in rows:
        item = dict(row)
        item["metrics"] = json.loads(item.pop("metrics_json"))
        output.append(item)
    return output
