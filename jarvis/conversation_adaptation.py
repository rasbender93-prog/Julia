"""Context-aware conversational style helpers for JARVIS.

This module provides conservative, explainable signals. It does not claim to
read emotions or infer a user's mental state. A language model may use these
hints alongside the actual message and conversation context.
"""
from dataclasses import dataclass, asdict
import re

@dataclass(frozen=True)
class ConversationProfile:
    language: str = "pt-BR"
    tone: str = "natural"
    verbosity: str = "adaptive"
    empathy: str = "attentive"
    humor: str = "contextual"
    ask_before_assuming: bool = True

def get_default_profile():
    return asdict(ConversationProfile())

def analyze_message(text: str) -> dict:
    """Return weak linguistic cues; never label sarcasm as certain."""
    value = (text or "").strip()
    low = value.casefold()
    sarcasm_cues = [
        r"claro, né", r"aham", r"até parece", r"que maravilha",
        r"parabéns pra mim", r"só que não", r"ótimo\.\.\.",
        r"perfeito\.\.\.", r"nossa, que surpresa"
    ]
    irony = any(re.search(p, low) for p in sarcasm_cues) or (
        ("!!!" in value or "..." in value) and
        any(w in low for w in ("maravilhoso", "perfeito", "genial", "ótimo"))
    )
    frustration = any(w in low for w in (
        "não funciona", "está ruim", "de novo", "frustrante",
        "não era isso", "você não entendeu"
    ))
    urgency = any(w in low for w in ("urgente", "agora", "imediatamente"))
    return {
        "possible_irony_or_sarcasm": bool(irony),
        "possible_frustration": bool(frustration),
        "possible_urgency": bool(urgency),
        "confidence": "low",
        "instruction": (
            "Considere o contexto e não interprete literalmente sem cautela; "
            "se a intenção continuar ambígua, faça uma pergunta breve."
            if irony else
            "Reconheça a possível dificuldade sem exagerar a emoção atribuída."
            if frustration else
            "Responda de forma natural, clara e proporcional ao pedido."
        )
    }

def build_response_guidance(text: str, context: str = "") -> dict:
    """Produce prompt guidance; does not generate or send a reply."""
    cues = analyze_message(text)
    return {
        "profile": get_default_profile(),
        "cues": cues,
        "context_available": bool((context or "").strip()),
        "guidance": [
            "Use português brasileiro por padrão, acompanhando o idioma do usuário.",
            "Adapte formalidade e profundidade ao assunto, não à identidade presumida.",
            "Demonstre empatia reconhecendo o problema; não alegue sentir emoções.",
            "Entenda humor, ironia e sarcasmo como hipóteses contextuais, não certezas.",
            "Não invente lembranças nem diga que executou ações sem confirmação.",
            "Evite perguntas repetidas quando a conversa já contém a resposta."
        ]
    }
