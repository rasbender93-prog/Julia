from .departments import BY_ID, classify
from .policy import evaluate

def route_request(text: str, requested_department: str | None = None, action: str = "assist") -> dict:
    department_id = requested_department or classify(text)
    if department_id not in BY_ID:
        raise ValueError("Departamento desconhecido.")
    decision = evaluate(department_id, action)
    if not decision.allowed:
        raise PermissionError(decision.reason)
    dept = BY_ID[department_id]
    return {
        "department": {"id": dept.id, "title": dept.title},
        "capabilities": list(dept.capabilities),
        "human_review_required": decision.human_review,
        "policy_reason": decision.reason,
        "execution": "advisory_only",
        "knowledge_sources": ["JARVIS local memory", "configured providers", "NOMAD when verified"],
    }
