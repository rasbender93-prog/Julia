"""Revisão semanal de versões públicas; gera proposta, nunca atualiza o sistema sozinho."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
import requests
from .config import ROOT
from .database import audit
from .language_interface import get_preferences

REPOS = [
    "THUSI-Lab/GameScaling",
    "open-jarvis/OpenJarvis",
    "screenpipe/screenpipe",
    "simular-ai/Agent-S",
    "Twigpine/openclaude",
    "MoonshotAI/Kimi-K3",
    "awslabs/cli-agent-orchestrator",
    "OrchestratorInc/agent-orchestrator",
    "HarnessMD/munder-difflin",
    "AFilipe-IT/CyberSecurity",
    "Universidade-Livre/ciencia-da-computacao",
    "wide-trace/open-higgsfield",
    "VAST-AI-Research/TripoSplat",
    "Moh4696/cinematic-skill",
]


def run_review() -> dict:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "JARVIS-Weekly-Review"}
    results = []
    for repo in REPOS:
        item = {"repository": repo, "status": "unknown"}
        try:
            r = requests.get(f"https://api.github.com/repos/{repo}/commits", params={"per_page": 1}, headers=headers, timeout=15)
            if r.status_code == 200 and r.json():
                c = r.json()[0]
                item.update(status="checked", latest_commit=c.get("sha", "")[:12],
                            date=c.get("commit", {}).get("committer", {}).get("date"),
                            url=c.get("html_url"))
            else:
                item.update(status="unavailable", http_status=r.status_code)
        except Exception as exc:
            item.update(status="error", error=type(exc).__name__)
        results.append(item)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "policy": "Review only: no pip install, no code execution, no automatic merge or policy changes.",
        "repositories": results,
        "language_interface_review": {**get_preferences(), "policy": "Revisar a cada 30 dias; nunca alterar o perfil sem consentimento."},
        "approval_steps": ["verificar changelog e licença", "avaliar segurança e dependências", "comparar requisitos de hardware", "testar em sandbox", "aprovar manualmente", "manter rollback"]
    }
    out = ROOT / "weekly_review.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    audit("weekly_review", f"Relatório semanal criado em {out.name}")
    return report

if __name__ == "__main__":
    print(json.dumps(run_review(), ensure_ascii=False, indent=2))
