"""Versioned language interface preferences and periodic review."""
from __future__ import annotations
from datetime import datetime, timezone, timedelta
from .database import connect, audit

PROFILES = {
    "empathetic": "Use linguagem acolhedora, respeitosa e natural. Reconheça emoções quando forem relevantes, sem exagerar, sem intimidade presumida e sem fingir experiências humanas. Faça perguntas claras, uma por vez, e explique limites com gentileza.",
    "balanced": "Use linguagem clara, cordial e objetiva. Ajuste a profundidade ao pedido, reconheça incertezas e evite formalidade desnecessária.",
    "technical": "Priorize precisão técnica, estrutura, premissas, unidades e limitações. Mantenha cordialidade e explique termos especializados."
}
VERSION = "1.0.0"
REVIEW_DAYS = 30

def get_preferences() -> dict:
    with connect() as c:
        row = c.execute("SELECT value,updated_at FROM jarvis_settings WHERE key='language_profile'").fetchone()
    style = row["value"] if row and row["value"] in PROFILES else "empathetic"
    updated = row["updated_at"] if row else None
    needs_review = True
    if updated:
        try:
            needs_review = datetime.now(timezone.utc) - datetime.fromisoformat(updated) >= timedelta(days=REVIEW_DAYS)
        except ValueError:
            pass
    return {"profile": style, "available_profiles": list(PROFILES), "version": VERSION,
            "last_reviewed": updated, "review_interval_days": REVIEW_DAYS,
            "review_due": needs_review, "description": PROFILES[style]}

def set_profile(profile: str) -> dict:
    if profile not in PROFILES:
        raise ValueError("Perfil de linguagem inválido.")
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("""INSERT INTO jarvis_settings(key,value,updated_at) VALUES('language_profile',?,?)
                     ON CONFLICT(key) DO UPDATE SET value=excluded.value,updated_at=excluded.updated_at""",
                  (profile, now))
    audit("language_profile_updated", f"Perfil de linguagem definido: {profile}")
    return get_preferences()

def system_instruction() -> str:
    prefs = get_preferences()
    return "Diretriz de interação (perfil " + prefs["profile"] + "): " + prefs["description"]
