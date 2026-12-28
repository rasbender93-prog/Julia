"""No-cost, no-mutation planning for a future JARVIS always-on host.

This module does not scan networks, provision devices, create accounts, install
software, change routes/firewalls, or start VPN services.
"""
from __future__ import annotations

DEVICES = {"none", "raspberry", "nas", "mini_pc", "other"}
SYSTEMS = {"unknown", "linux", "windows", "nas_os"}
NETWORKS = {"unknown", "public_ip", "cgnat"}


def build_plan(device: str = "none", operating_system: str = "unknown", connection: str = "unknown") -> dict:
    device = (device or "none").strip().lower()
    operating_system = (operating_system or "unknown").strip().lower()
    connection = (connection or "unknown").strip().lower()
    if device not in DEVICES:
        raise ValueError("Tipo de equipamento não reconhecido.")
    if operating_system not in SYSTEMS:
        raise ValueError("Sistema operacional não reconhecido.")
    if connection not in NETWORKS:
        raise ValueError("Tipo de conexão não reconhecido.")

    if device == "none":
        state = "waiting_for_host"
        recommendation = "Não há equipamento disponível para manter o núcleo ligado. Não é possível obter disponibilidade 24/7 gratuita sem um equipamento ligado ou um serviço externo."
        phases = [
            "Manter o JARVIS em modo local no Windows enquanto ele estiver ligado.",
            "Quando houver equipamento reaproveitável, verificar CPU ARM64/x86_64, memória, armazenamento e suporte a Linux/Docker.",
            "Preferir equipamento já existente (NAS compatível, mini-PC ou Raspberry Pi) antes de comprar qualquer coisa.",
            "Só depois da escolha do host, preparar o sistema operacional e testar armazenamento persistente e restauração de backup.",
            "Verificar o tipo de acesso à internet; CGNAT pode impedir conexões VPN de entrada.",
            "Configurar OpenVPN e HTTPS apenas após revisão e aprovação explícita, com identidade individual por dispositivo.",
        ]
    else:
        state = "inventory_needed"
        recommendation = "Há um equipamento indicado, mas ainda é necessário confirmar suas especificações e compatibilidade antes de preparar a implantação."
        phases = [
            "Confirmar modelo, arquitetura do processador, RAM livre, armazenamento e disponibilidade elétrica/rede.",
            "Confirmar suporte do sistema operacional a Docker Engine e atualizações de segurança.",
            "Definir armazenamento persistente e uma cópia de backup independente.",
            "Verificar CGNAT/IP público sem alterar roteador ou firewall.",
            "Revisar plano de implantação e obter autorização antes de instalar, configurar VPN ou alterar rede.",
        ]

    network_note = {
        "unknown": "A conectividade de entrada ainda não foi verificada; nenhuma sondagem de rede foi executada.",
        "public_ip": "IP público informado, ainda não verificado; isso não garante acessibilidade nem dispensa firewall e VPN.",
        "cgnat": "CGNAT informado: conexões de entrada podem não funcionar diretamente; avaliar alternativas privadas sem abrir portas.",
    }[connection]
    return {
        "version": "5.5.0",
        "deployment_goal": "self_hosted_always_on",
        "device": device,
        "operating_system": operating_system,
        "connection": connection,
        "readiness": state,
        "always_on_available": False,
        "free_path": "reuse_existing_hardware_only",
        "recommendation": recommendation,
        "network_note": network_note,
        "phases": phases,
        "minimum_host_guidance": {
            "architecture": "ARM64 or x86_64",
            "cpu": "2 cores recommended for a lightweight API deployment",
            "memory": "4 GB RAM recommended as a practical starting point; more for local AI models",
            "storage": "At least 32 GB plus separate backup storage; actual needs depend on database and files",
            "software": "Maintained Linux distribution and Docker Engine/Compose support",
        },
        "cost_guard": {"paid_services_allowed": False, "accounts_created": False, "billing_enabled": False},
        "mutations": {"network_scanned": False, "firewall_changed": False, "router_changed": False,
                      "software_installed": False, "vpn_started": False, "credentials_created": False},
        "availability_note": "Without a separate powered-on host or external service, JARVIS cannot remain available while the Windows computer is off.",
    }
