"""JARVIS 7.28: virtual control and supervision design sandbox.
Purely documentary state-machine simulation; never connects to physical equipment.
"""
from __future__ import annotations

ALLOWED_EVENT_TYPES = {"operator_review", "synthetic_threshold", "scheduled_review", "manual_reset"}


def status():
    return {
        "module": "JARVIS 7.28 Virtual Control & Supervision Lab",
        "available": True,
        "capabilities": [
            "abstract process-flow documentation",
            "finite-state-machine validation and simulation",
            "synthetic alarm/event scenarios",
            "event-history and review checklist",
            "requirements and hazard-documentation template",
        ],
        "physical_io": False,
        "disabled": ["GPIO/serial/USB access", "actuator commands", "pump/heater/motor/valve control", "network device discovery", "automatic process execution"],
        "safety_note": "Simulation only. Not a safety instrumented system, process controller, operating procedure, or validated risk assessment.",
    }


def simulate_state_machine(data):
    states = data.get("states")
    initial = str(data.get("initial_state", "")).strip()
    transitions = data.get("transitions", [])
    requested = data.get("event_sequence", [])
    if not isinstance(states, list) or not 1 <= len(states) <= 20:
        raise ValueError("Informe de 1 a 20 estados.")
    states = [str(s).strip() for s in states]
    if any(not s or len(s) > 40 for s in states) or len(set(states)) != len(states):
        raise ValueError("Estados devem ser únicos e conter até 40 caracteres.")
    if initial not in states:
        raise ValueError("Estado inicial precisa pertencer à lista de estados.")
    if not isinstance(transitions, list) or len(transitions) > 60:
        raise ValueError("Informe até 60 transições.")
    edges = set()
    for edge in transitions:
        if not isinstance(edge, dict):
            raise ValueError("Cada transição deve conter origem e destino.")
        a, b = str(edge.get("from", "")), str(edge.get("to", ""))
        if a not in states or b not in states:
            raise ValueError("Transição referencia estado inexistente.")
        edges.add((a, b))
    if not isinstance(requested, list) or len(requested) > 100:
        raise ValueError("Informe até 100 eventos para simulação.")
    current, history, rejected = initial, [initial], []
    for target in requested:
        target = str(target)
        if (current, target) in edges:
            current = target
            history.append(current)
        else:
            rejected.append({"from": current, "requested": target, "reason": "transição não documentada"})
    return {"mode": "finite_state_simulation", "initial_state": initial, "final_state": current,
            "state_history": history, "accepted_transitions": len(history)-1,
            "rejected_transitions": rejected, "physical_execution": False,
            "note": "Execução lógica em memória; não envia comandos nem representa um equipamento real."}


def review_event(data):
    kind = data.get("event_type")
    if kind not in ALLOWED_EVENT_TYPES:
        raise ValueError("Tipo de evento não reconhecido.")
    title = str(data.get("title", "")).strip()
    if not 3 <= len(title) <= 100:
        raise ValueError("Título deve conter entre 3 e 100 caracteres.")
    severity = data.get("severity", "informational")
    if severity not in {"informational", "review", "critical_demo"}:
        raise ValueError("Classificação documental inválida.")
    return {"mode": "supervision_event_record", "event_type": kind, "title": title,
            "severity": severity, "source": "user_supplied_or_synthetic", "requires_human_review": True,
            "automatic_response": False, "physical_action": False}


def requirements_template():
    return {"mode": "requirements_checklist", "sections": [
        {"id": "purpose", "label": "Finalidade e limites do sistema", "required": True},
        {"id": "signals", "label": "Sinais, unidades, origem e qualidade dos dados", "required": True},
        {"id": "states", "label": "Estados permitidos e transições documentadas", "required": True},
        {"id": "alarms", "label": "Alarmes, prioridades e escalonamento humano", "required": True},
        {"id": "hazards", "label": "Perigos, salvaguardas e análise por profissional competente", "required": True},
        {"id": "validation", "label": "Critérios de teste, evidências e aprovação", "required": True},
        {"id": "change", "label": "Controle de alterações e histórico", "required": True},
    ], "note": "Modelo documental; não substitui análise de risco, normas aplicáveis ou validação independente."}
