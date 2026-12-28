"""Local-first, approval-gated orchestration foundation.

This module deliberately records plans and agent-to-agent messages without
starting external CLI processes. Runtime adapters can be added behind this
contract after isolation and permission enforcement are implemented.
"""
from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from .database import connect, audit

AGENTS = [
    {"id": "supervisor", "name": "Coordenador", "role": "supervisor", "description": "Decompõe solicitações, propõe especialistas e acompanha entregas.", "capabilities": ["planejamento", "delegação", "síntese"], "permissions": ["read_task_board", "propose_assignments", "request_approval"]},
    {"id": "researcher", "name": "Pesquisador", "role": "researcher", "description": "Pesquisa acadêmica, revisão de fontes e síntese bibliográfica.", "capabilities": ["pesquisa", "medicina", "neurociência", "filosofia"], "permissions": ["read_task_board", "write_reports"]},
    {"id": "developer", "name": "Desenvolvedor", "role": "developer", "description": "Analisa arquitetura, propõe alterações e prepara testes de software.", "capabilities": ["python", "arquitetura", "testes", "integrações"], "permissions": ["read_task_board", "write_proposals", "run_tests_in_sandbox"]},
    {"id": "reviewer", "name": "Revisor", "role": "reviewer", "description": "Revisão independente de qualidade, consistência e regressões.", "capabilities": ["revisão", "qualidade", "documentação"], "permissions": ["read_only", "write_review"]},
    {"id": "security", "name": "Analista de segurança", "role": "security", "description": "Auditoria defensiva, dependências e configuração segura.", "capabilities": ["defesa_cibernética", "hardening", "análise_de_risco"], "permissions": ["read_only", "write_findings"]},
    {"id": "simulation", "name": "Simulação e biomecânica", "role": "simulation", "description": "Modelagem educacional, robótica simulada e análise biomecânica não clínica.", "capabilities": ["robótica_simulada", "biomecânica", "modelagem"], "permissions": ["read_task_board", "write_reports", "simulation_only"]},
    {"id": "mechanical", "name": "Engenharia mecânica", "role": "engineering", "description": "Requisitos, conceitos mecânicos, cálculos preliminares e simulações.", "capabilities": ["mecânica", "materiais", "cinemática", "simulação"], "permissions": ["read_task_board", "write_design_briefs", "simulation_only"]},
    {"id": "electrical", "name": "Engenharia elétrica", "role": "engineering", "description": "Eletrônica conceitual e circuitos de baixa tensão em simulação.", "capabilities": ["elétrica", "eletrônica", "sensores", "circuitos_simulados"], "permissions": ["read_task_board", "write_design_briefs", "low_voltage_simulation_only"]},
    {"id": "cad", "name": "CAD e impressão 3D", "role": "cad", "description": "Modelagem paramétrica e protótipos não estruturais para fabricação aditiva.", "capabilities": ["CAD", "OpenSCAD", "malhas_3D", "impressão_3D"], "permissions": ["read_task_board", "write_cad_drafts", "human_review_before_fabrication"]},
]

VALID_STATES = {"proposed", "approved", "in_progress", "blocked", "review", "done", "cancelled"}
VALID_PRIORITY = {"low", "normal", "high"}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _dict(row):
    item = dict(row)
    for key in ("capabilities", "permissions", "metadata"):
        if key in item and item[key]:
            try:
                item[key] = json.loads(item[key])
            except (TypeError, json.JSONDecodeError):
                pass
    return item


def recommend_agent(title: str, description: str = "") -> str:
    text = f"{title} {description}".lower()
    rules = [
        ("security", ("segurança", "cibern", "vulnerab", "hardening", "incidente", "dependência", "firewall", "siem")),
        ("cad", ("impressão 3d", "impressao 3d", "openscad", "modelo 3d", "modelagem 3d", "cad", "stl")),
        ("mechanical", ("engenharia mecânica", "engenharia mecanica", "mecânica", "mecanica", "materiais", "cinemática")),
        ("electrical", ("engenharia elétrica", "engenharia eletrica", "circuito", "eletrônica", "eletronica", "sensor")),
        ("simulation", ("robótica", "robô", "drone", "biomec", "simula", "movimento")),
        ("researcher", ("pesquisa", "artigo", "medicina", "neuro", "filosofia", "referência", "bibliografia")),
        ("developer", ("código", "program", "api", "integração", "desenvolv", "bug", "software", "jarvis")),
    ]
    for agent_id, terms in rules:
        if any(term in text for term in terms):
            return agent_id
    return "supervisor"


def list_agents():
    result=[]
    for a in AGENTS:
        executable=a["id"] in {"developer", "reviewer"}
        result.append({**a, "runtime": "fixed_pytest_runner" if executable else "catalog_only",
                       "available": executable, "execution_enabled": executable,
                       "runtime_scope": "somente suíte fixa pytest do repositório" if executable else "sem executor habilitado"})
    return result


def create_task(title: str, description: str = "", priority: str = "normal", assigned_to: str | None = None):
    if priority not in VALID_PRIORITY:
        raise ValueError("Prioridade inválida.")
    valid_ids = {a["id"] for a in AGENTS}
    suggested = recommend_agent(title, description)
    assignee = assigned_to or suggested
    if assignee not in valid_ids:
        raise ValueError("Agente não reconhecido.")
    task_id = "task-" + uuid.uuid4().hex[:12]
    created = _now()
    with connect() as c:
        c.execute("""INSERT INTO orchestration_tasks
            (id,title,description,priority,assigned_to,suggested_agent,status,approval_required,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?,?)""",
            (task_id, title.strip(), description.strip(), priority, assignee, suggested,
             "proposed", 1, created, created))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",
                  (task_id, "task_proposed", json.dumps({"assigned_to": assignee, "suggested_agent": suggested}), created))
    audit("orchestration_task_proposed", f"{task_id}: {title[:120]}")
    return get_task(task_id)


def get_task(task_id: str):
    with connect() as c:
        row = c.execute("SELECT * FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone()
    return _dict(row) if row else None


def list_tasks(limit: int = 100):
    with connect() as c:
        rows = c.execute("SELECT * FROM orchestration_tasks ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [_dict(r) for r in rows]


def approve_task(task_id: str):
    with connect() as c:
        row = c.execute("SELECT status FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            return None
        if row["status"] != "proposed":
            raise ValueError("Somente tarefas propostas podem ser aprovadas.")
        now = _now()
        c.execute("UPDATE orchestration_tasks SET status='approved',approval_required=0,updated_at=? WHERE id=?", (now, task_id))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)", (task_id, "human_approved_plan", "Aprovação do plano registrada; nenhuma execução foi iniciada.", now))
    audit("orchestration_plan_approved", task_id)
    return get_task(task_id)


def update_task_state(task_id: str, state: str, note: str = ""):
    if state not in VALID_STATES:
        raise ValueError("Estado inválido.")
    with connect() as c:
        row = c.execute("SELECT status FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            return None
        if row["status"] == "proposed" and state not in {"proposed", "approved", "cancelled"}:
            raise ValueError("A tarefa precisa ser aprovada antes de avançar.")
        if state == "in_progress":
            raise ValueError("Execução de agentes ainda não está habilitada nesta versão.")
        now = _now()
        c.execute("UPDATE orchestration_tasks SET status=?,updated_at=? WHERE id=?", (state, now, task_id))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)", (task_id, "state_changed", json.dumps({"state": state, "note": note[:1000]}), now))
    audit("orchestration_task_state", f"{task_id}: {state}")
    return get_task(task_id)


def add_message(task_id: str, to_agent: str, body: str, act: str = "inform"):
    if to_agent not in {a["id"] for a in AGENTS}:
        raise ValueError("Agente destinatário não reconhecido.")
    if act not in {"request", "inform", "propose", "query", "agree", "refuse", "done"}:
        raise ValueError("Tipo de mensagem inválido.")
    with connect() as c:
        if not c.execute("SELECT 1 FROM orchestration_tasks WHERE id=?", (task_id,)).fetchone():
            return None
        message_id = "msg-" + uuid.uuid4().hex[:12]
        now = _now()
        c.execute("INSERT INTO orchestration_messages(id,task_id,sender,recipient,act,body,created_at) VALUES(?,?,?,?,?,?,?)",
                  (message_id, task_id, "human", to_agent, act, body.strip(), now))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",
                  (task_id, "message_recorded", json.dumps({"message_id": message_id, "recipient": to_agent, "delivery": "not_dispatched"}), now))
    audit("orchestration_message_recorded", f"{message_id} -> {to_agent}; not dispatched")
    return {"id": message_id, "task_id": task_id, "sender": "human", "recipient": to_agent,
            "act": act, "body": body.strip(), "delivery": "not_dispatched", "created_at": now}


def list_messages(task_id: str):
    with connect() as c:
        rows = c.execute("SELECT * FROM orchestration_messages WHERE task_id=? ORDER BY created_at", (task_id,)).fetchall()
    return [dict(r) for r in rows]


def list_events(limit: int = 100):
    with connect() as c:
        rows = c.execute("SELECT * FROM orchestration_events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]
