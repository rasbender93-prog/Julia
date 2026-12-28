"""Descoberta segura de uma instalação externa de Academic Research Skills.

O conector não executa scripts, hooks ou agentes do repositório externo.
Ele apenas verifica diretórios e lê metadados YAML simples de SKILL.md.
"""
from __future__ import annotations
import os
import re
from pathlib import Path

SKILL_DIRS = {
    "deep-research": "Pesquisa bibliográfica, síntese e avaliação de evidências",
    "academic-paper": "Planejamento, redação, revisão e formatação acadêmica",
    "academic-paper-reviewer": "Revisão crítica multidimensional e re-revisão",
    "academic-pipeline": "Orquestração do fluxo de pesquisa à publicação",
    "sr-screener": "Triagem de estudos e apoio ao fluxo PRISMA",
}

UPSTREAM = "https://github.com/Imbad0202/academic-research-skills"
LICENSE = "CC BY-NC 4.0"

def _frontmatter(path: Path) -> dict:
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return {}
    if not raw.startswith("---"):
        return {}
    end = raw.find("\n---", 3)
    if end < 0:
        return {}
    result = {}
    for line in raw[3:end].splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if match:
            result[match.group(1)] = match.group(2).strip().strip('"').strip("'")
    return result

def discover_ars(base_path: str | None = None) -> dict:
    configured = base_path or os.getenv("JARVIS_ARS_PATH", "")
    candidates = []
    if configured:
        candidates.append(Path(configured).expanduser())
    skills = {}
    root = next((p.resolve() for p in candidates if p.exists() and p.is_dir()), None)
    if root:
        for skill_id, description in SKILL_DIRS.items():
            manifest = root / skill_id / "SKILL.md"
            meta = _frontmatter(manifest) if manifest.is_file() else {}
            skills[skill_id] = {
                "available": manifest.is_file(),
                "version": meta.get("version", "unknown"),
                "description": meta.get("description", description),
            }
    else:
        skills = {
            skill_id: {"available": False, "version": None, "description": description}
            for skill_id, description in SKILL_DIRS.items()
        }
    available = sum(1 for item in skills.values() if item["available"])
    return {
        "provider": "academic-research-skills",
        "upstream": UPSTREAM,
        "license": LICENSE,
        "installation_detected": root is not None,
        "skills_available": available,
        "skills": skills,
        "integration_mode": "external_read_only_metadata",
        "execution_enabled": False,
        "note": (
            "O JARVIS detecta metadados, mas não executa código externo. "
            "A licença CC BY-NC 4.0 exige análise específica antes de qualquer "
            "redistribuição ou uso comercial do conteúdo do ARS."
        ),
    }
