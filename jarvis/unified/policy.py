from dataclasses import dataclass

HIGH_IMPACT = {"legal", "medicine", "genetics", "chemistry"}

@dataclass(frozen=True)
class Decision:
    allowed: bool
    human_review: bool
    reason: str

BLOCKED_ACTIONS = {
    "execute_experiment", "submit_legal_filing", "provide_final_diagnosis",
    "release_chemical_protocol", "modify_live_genome", "deploy_to_production",
}

def evaluate(department: str, action: str) -> Decision:
    if action in BLOCKED_ACTIONS:
        return Decision(False, True, "Ação externa ou de alto impacto bloqueada para execução autônoma.")
    if department in HIGH_IMPACT:
        return Decision(True, True, "Assistência permitida; revisão especializada obrigatória antes do uso consequential.")
    return Decision(True, department == "reviewer", "Tarefa permitida sob autonomia supervisionada.")
