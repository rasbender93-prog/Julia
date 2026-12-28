"""Defensive security learning and local posture helpers."""
from __future__ import annotations
import platform
import subprocess
import psutil
from .config import ROOT
from .database import audit

CYBER_REPOSITORY_SOURCES = [
    {"repository": "Universidade-Livre/ciencia-da-computacao",
     "focus": "fundamentos, criptografia, SAST/DAST/IAST, SIEM, forense digital, LGPD e segurança de aplicações",
     "url": "https://github.com/Universidade-Livre/ciencia-da-computacao/blob/main/specializations/cybersecurity.md"},
    {"repository": "AFilipe-IT/CyberSecurity",
     "focus": "análise de tráfego, firewall, IDS/IPS e detecção defensiva com aprendizado de máquina",
     "url": "https://github.com/AFilipe-IT/CyberSecurity"},
]
DEFENSIVE_CURRICULUM = [
    {"module": "fundamentos", "topics": ["confidencialidade, integridade e disponibilidade", "gestão de ativos e riscos", "modelagem de ameaças"]},
    {"module": "identidade_e_criptografia", "topics": ["MFA e gestão de credenciais", "hashes e criptografia em repouso/trânsito", "chaves públicas e privadas"]},
    {"module": "seguranca_de_software", "topics": ["OWASP e validação de entrada", "SAST, DAST e análise de dependências", "gestão de segredos e revisão de código"]},
    {"module": "monitoramento", "topics": ["logs e SIEM", "firewall e telemetria de rede", "IDS/IPS em laboratório próprio e dados de teste"]},
    {"module": "resposta_e_privacidade", "topics": ["preservação de evidências", "resposta a incidentes", "LGPD e minimização de dados"]},
]

def _powershell(command: str) -> str:
    if platform.system() != "Windows":
        return "Disponível somente no Windows."
    try:
        p = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                           capture_output=True, text=True, timeout=12, check=False)
        return (p.stdout or p.stderr or "Sem saída.").strip()[:4000]
    except Exception as exc:
        return f"Consulta indisponível: {type(exc).__name__}"

def local_security_posture() -> dict:
    system = platform.system()
    result = {
        "scope": "Somente este computador; nenhuma varredura de rede foi executada.",
        "system": platform.platform(),
        "running_processes": len(list(psutil.process_iter(attrs=["pid"]))),
        "firewall": "Não consultado", "antivirus": "Não consultado",
        "recommendations": [
            "Mantenha sistema e navegador atualizados.",
            "Ative firewall e proteção em tempo real.",
            "Use autenticação multifator e senhas exclusivas.",
            "Faça cópias de segurança e teste a restauração.",
            "Revise alertas no aplicativo de segurança do sistema."
        ]}
    if system == "Windows":
        result["firewall"] = _powershell("Get-NetFirewallProfile | Select-Object Name,Enabled | ConvertTo-Json -Compress")
        result["antivirus"] = _powershell("Get-MpComputerStatus | Select-Object AntivirusEnabled,RealTimeProtectionEnabled,AntivirusSignatureLastUpdated | ConvertTo-Json -Compress")
    audit("cyber_local_audit", "Auditoria defensiva local solicitada")
    return result

def learning_path() -> dict:
    audit("cyber_learning_path", "Trilha defensiva consultada")
    return {"mode": "defensive_education", "sources": CYBER_REPOSITORY_SOURCES,
            "modules": DEFENSIVE_CURRICULUM,
            "practice_policy": "Exercícios apenas em código próprio, dados sintéticos ou laboratório explicitamente autorizado.",
            "excluded_actions": ["exploração de terceiros", "persistência", "evasão", "roubo de credenciais", "varredura não autorizada"]}

def local_dependency_inventory() -> dict:
    requirements = ROOT / "requirements.txt"
    entries = []
    if requirements.exists():
        for line in requirements.read_text(encoding="utf-8").splitlines():
            item = line.strip()
            if item and not item.startswith("#"):
                entries.append(item)
    audit("cyber_dependency_inventory", f"{len(entries)} dependências declaradas listadas")
    return {"scope": "Inventário declarativo do próprio JARVIS; não verifica CVEs nem consulta a rede.",
            "requirements_file": "requirements.txt", "dependencies": entries,
            "next_checks": ["gerar lockfile reproduzível", "executar scanner de dependências em CI", "revisar licenças", "testar atualizações em ambiente isolado"]}

def incident_guidance(summary: str) -> dict:
    if not summary or len(summary) > 2000:
        raise ValueError("Descreva o alerta em até 2.000 caracteres.")
    audit("cyber_incident_guidance", "Plano de resposta solicitado")
    return {"incident_summary": summary,
            "actions": ["Registre horário, mensagem de alerta e sistema afetado.",
                        "Não abra anexos nem execute arquivos suspeitos.",
                        "Use a ferramenta de segurança já instalada para verificar o dispositivo.",
                        "Se houver indício de comprometimento, peça ajuda ao responsável técnico e siga o procedimento oficial de isolamento do equipamento.",
                        "Troque credenciais potencialmente expostas a partir de um dispositivo confiável e habilite MFA.",
                        "Preserve registros para análise; não tente retaliar ou acessar o sistema de origem."],
            "automatic_changes": False, "approval_required_for_containment": True}
