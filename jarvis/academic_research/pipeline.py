"""Registro auditável do fluxo acadêmico do JARVIS.

Este módulo gerencia projetos, etapas e checkpoints. Não afirma executar
as capacidades especializadas do ARS; atua como camada de controle nativa.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from ..database import connect

STAGES = (
    "research", "write", "integrity_pre_review", "review",
    "revise", "re_review", "final_integrity", "finalize", "process_summary"
)
STAGE_LABELS = {
    "research": "Pesquisa",
    "write": "Redação",
    "integrity_pre_review": "Integridade pré-revisão",
    "review": "Revisão crítica",
    "revise": "Revisão do manuscrito",
    "re_review": "Verificação das revisões",
    "final_integrity": "Integridade final",
    "finalize": "Finalização",
    "process_summary": "Registro do processo",
}
INTEGRITY_STAGES = {"integrity_pre_review", "final_integrity"}

def _now():
    return datetime.now(timezone.utc).isoformat()

def ensure_tables():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS academic_projects(
            id TEXT PRIMARY KEY, title TEXT NOT NULL, research_question TEXT NOT NULL,
            status TEXT NOT NULL, current_stage TEXT NOT NULL, metadata TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS academic_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL,
            stage TEXT NOT NULL, event_type TEXT NOT NULL, decision TEXT NOT NULL,
            note TEXT NOT NULL, artifacts TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(project_id) REFERENCES academic_projects(id))""")

def create_project(title: str, research_question: str, metadata: dict | None = None):
    ensure_tables()
    project_id = str(uuid.uuid4())
    now = _now()
    with connect() as c:
        c.execute(
            "INSERT INTO academic_projects VALUES(?,?,?,?,?,?,?,?)",
            (project_id, title, research_question, "active", STAGES[0],
             json.dumps(metadata or {}, ensure_ascii=False), now, now)
        )
        c.execute(
            "INSERT INTO academic_events(project_id,stage,event_type,decision,note,artifacts,created_at) VALUES(?,?,?,?,?,?,?)",
            (project_id, STAGES[0], "project_created", "pending",
             "Projeto criado; a etapa de pesquisa ainda depende de execução e confirmação.",
             "[]", now)
        )
    return get_project(project_id)

def list_projects():
    ensure_tables()
    with connect() as c:
        rows = c.execute("SELECT * FROM academic_projects ORDER BY updated_at DESC").fetchall()
    return [_project_dict(row) for row in rows]

def _project_dict(row):
    return {
        "id": row["id"], "title": row["title"],
        "research_question": row["research_question"],
        "status": row["status"], "current_stage": row["current_stage"],
        "metadata": json.loads(row["metadata"]),
        "created_at": row["created_at"], "updated_at": row["updated_at"],
    }

def get_project(project_id: str):
    ensure_tables()
    with connect() as c:
        row = c.execute("SELECT * FROM academic_projects WHERE id=?", (project_id,)).fetchone()
        if row is None:
            return None
        events = c.execute(
            "SELECT stage,event_type,decision,note,artifacts,created_at FROM academic_events WHERE project_id=? ORDER BY id",
            (project_id,)
        ).fetchall()
    result = _project_dict(row)
    result["events"] = [{
        "stage": e["stage"], "event_type": e["event_type"],
        "decision": e["decision"], "note": e["note"],
        "artifacts": json.loads(e["artifacts"]), "created_at": e["created_at"]
    } for e in events]
    result["stage_labels"] = STAGE_LABELS
    return result

def record_checkpoint(project_id: str, decision: str, note: str = "",
                      artifacts: list | None = None, integrity_verdict: str | None = None):
    ensure_tables()
    allowed_decisions = {"confirm", "revise", "reject", "major_revision", "minor_revision"}
    if decision not in allowed_decisions:
        raise ValueError("Decisão de checkpoint inválida.")
    with connect() as c:
        row = c.execute("SELECT * FROM academic_projects WHERE id=?", (project_id,)).fetchone()
        if row is None:
            raise KeyError("Projeto não encontrado.")
        stage = row["current_stage"]
        if row["status"] != "active":
            raise ValueError("O projeto não está ativo.")
        if stage in INTEGRITY_STAGES:
            if integrity_verdict != "pass":
                raise PermissionError("Etapas de integridade exigem verdict='pass'; não há avanço automático nem bypass.")
            if decision != "confirm":
                raise ValueError("Uma etapa de integridade aprovada só pode ser confirmada.")
        now = _now()
        next_stage = stage
        status = "active"
        if stage == "review" and decision == "reject":
            status = "stopped_by_editorial_decision"
        elif stage == "review" and decision in {"minor_revision", "major_revision"}:
            next_stage = "revise"
        elif stage == "review" and decision == "confirm":
            next_stage = "final_integrity"
        elif stage == "re_review" and decision == "major_revision":
            next_stage = "revise"
        elif stage == "re_review" and decision in {"confirm", "minor_revision"}:
            next_stage = "final_integrity"
        elif decision == "revise":
            next_stage = stage
        elif stage == "finalize" and decision == "confirm":
            next_stage = "process_summary"
        elif stage == "process_summary" and decision == "confirm":
            status = "completed"
        else:
            try:
                idx = STAGES.index(stage)
                next_stage = STAGES[min(idx + 1, len(STAGES) - 1)]
            except ValueError:
                raise ValueError("Etapa desconhecida.")
        c.execute("UPDATE academic_projects SET current_stage=?,status=?,updated_at=? WHERE id=?",
                  (next_stage, status, now, project_id))
        c.execute(
            "INSERT INTO academic_events(project_id,stage,event_type,decision,note,artifacts,created_at) VALUES(?,?,?,?,?,?,?)",
            (project_id, stage, "checkpoint", decision, note[:4000],
             json.dumps(artifacts or [], ensure_ascii=False), now)
        )
    return get_project(project_id)
