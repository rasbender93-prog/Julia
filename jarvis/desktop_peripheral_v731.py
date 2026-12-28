"""JARVIS 7.31: typed, least-privilege desktop adapter catalog.

This module describes adapter contracts only. It does not connect to applications,
read screens, inject input, execute shell commands, or modify external documents.
"""
from __future__ import annotations

ADAPTERS = (
    {
        "id": "windows_accessibility",
        "name": "Windows Accessibility",
        "target": "Windows desktop and accessible controls",
        "status": "template_only",
        "capabilities": ["list_accessible_windows", "read_accessible_control_labels", "focus_selected_window"],
        "write_actions": [],
        "requires_local_agent": True,
        "description": "Contrato futuro baseado em APIs de acessibilidade; não conectado nesta versão.",
    },
    {
        "id": "browser",
        "name": "Navegador",
        "target": "Browser tabs and web applications",
        "status": "template_only",
        "capabilities": ["list_user_selected_tabs", "read_current_page_title", "open_user_confirmed_url"],
        "write_actions": [],
        "requires_local_agent": False,
        "description": "Integração futura por conector explícito; sem leitura de abas nesta versão.",
    },
    {
        "id": "freecad",
        "name": "FreeCAD",
        "target": "CAD documents and project metadata",
        "status": "template_only",
        "capabilities": ["list_open_documents", "read_document_metadata", "open_selected_document"],
        "write_actions": [],
        "requires_local_agent": True,
        "description": "Contrato para integração CAD; não altera nem salva documentos.",
    },
    {
        "id": "arduino_ide",
        "name": "Arduino IDE",
        "target": "Embedded development workspace",
        "status": "template_only",
        "capabilities": ["list_projects", "read_build_status", "open_selected_project"],
        "write_actions": [],
        "requires_local_agent": True,
        "description": "Contrato para projetos embarcados; sem compilação ou gravação de placas.",
    },
    {
        "id": "raspberry_pi",
        "name": "Raspberry Pi",
        "target": "User-authorized local network device",
        "status": "template_only",
        "capabilities": ["read_device_identity", "read_service_status"],
        "write_actions": [],
        "requires_local_agent": True,
        "description": "Contrato futuro de consulta; sem SSH, shell remoto ou controle de GPIO.",
    },
)


def adapter_catalog():
    """Return JSON-safe adapter descriptions without claiming live connectivity."""
    return {
        "protocol": "JARVIS-Desktop-Peripheral/1",
        "mode": "catalog_only",
        "adapters": [dict(item, capabilities=list(item["capabilities"]), write_actions=list(item["write_actions"])) for item in ADAPTERS],
        "security": {
            "default_scope": "read_only",
            "external_writes_enabled": False,
            "arbitrary_shell_enabled": False,
            "screen_capture_enabled": False,
            "input_injection_enabled": False,
            "approval_required_for_external_actions": True,
        },
        "notice": "Modelos de integração, não conexões ativas. Nenhum aplicativo externo é controlado por esta rota.",
    }
