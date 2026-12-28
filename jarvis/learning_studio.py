"""JARVIS study studio: learning scaffolds tied to existing project evidence."""
from __future__ import annotations
import uuid
from datetime import datetime, timezone

def create_study_plan(topic: str, learner_goal: str, prior_knowledge: str="") -> dict:
    topic=(topic or "").strip(); goal=(learner_goal or "").strip()
    if len(topic)<3 or len(goal)<8: raise ValueError("Informe tema e objetivo de aprendizagem.")
    return {"id":str(uuid.uuid4()),"topic":topic,"goal":goal,
      "prior_knowledge":prior_knowledge[:1500],
      "sequence":[
        {"stage":"orient","task":"Definir o problema e os conceitos-chave."},
        {"stage":"explain","task":"Construir explicação progressiva com exemplos."},
        {"stage":"model","task":"Representar o mecanismo por diagrama ou modelo."},
        {"stage":"practice","task":"Resolver um exercício novo sem consultar a solução."},
        {"stage":"reflect","task":"Explicar o raciocínio e identificar lacunas."}],
      "evidence_policy":"Separar conhecimento geral de afirmações apoiadas por referências do catálogo.",
      "created_at":datetime.now(timezone.utc).isoformat()}

def build_skill_outline(title: str, learning_objectives: list[str], concepts: list[str],
                        decision_rules: list[str], anti_patterns: list[str]) -> dict:
    title=(title or "").strip()
    if len(title)<3: raise ValueError("Título do material muito curto.")
    if not learning_objectives: raise ValueError("Informe ao menos um objetivo.")
    return {"slug":"-".join(title.lower().split())[:80],"title":title,
      "learning_objectives":[x[:500] for x in learning_objectives[:30]],
      "concepts":[x[:500] for x in concepts[:80]],
      "decision_rules":[x[:700] for x in decision_rules[:50]],
      "anti_patterns":[x[:700] for x in anti_patterns[:50]],
      "chapters_loaded_on_demand":True,
      "copyright_policy":"Estrutura de estudo e paráfrases próprias; não reproduzir capítulos ou trechos extensos de obras protegidas.",
      "source_attestation_required":True}
