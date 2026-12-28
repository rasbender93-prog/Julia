"""JARVIS 7.34: supervised Windows UI Automation and safe application adapters.

UIA inspection is read-only. Invoking a named Button requires confirmation and
revalidates the current foreground window. No arbitrary text entry or shell execution.
"""
from __future__ import annotations
import platform
from .config import env


def inspect_elements(limit: int = 80) -> dict:
    if platform.system() != "Windows":
        return {"available": False, "platform": platform.system(), "elements": [],
                "notice": "Windows UI Automation requer o agente local Windows."}
    try:
        from pywinauto import Desktop
    except ImportError:
        return {"available": False, "platform": "Windows", "elements": [],
                "notice": "Instale pywinauto no agente local para habilitar UI Automation."}
    try:
        win = Desktop(backend="uia").get_active()
        items = []
        for control in win.descendants():
            if len(items) >= max(1, min(int(limit), 120)):
                break
            try:
                info = control.element_info
                name = (info.name or "").strip()
                ctype = info.control_type or ""
                if not name and ctype not in {"Button", "TabItem", "MenuItem", "Edit", "ComboBox"}:
                    continue
                items.append({"name": name[:120], "control_type": ctype[:40],
                              "automation_id": (info.automation_id or "")[:80],
                              "enabled": bool(info.enabled), "invoke_supported": ctype == "Button"})
            except Exception:
                continue
        return {"available": True, "window": (win.window_text() or "")[:200],
                "elements": items, "notice": "Inspeção de elementos acessíveis; nenhum conteúdo de campos foi lido."}
    except Exception as exc:
        return {"available": False, "platform": "Windows", "elements": [],
                "notice": f"Não foi possível inspecionar a janela ativa: {type(exc).__name__}."}


def invoke_button(name: str, automation_id: str, confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a ativação do botão acessível."}
    if platform.system() != "Windows":
        raise RuntimeError("UI Automation está disponível somente no agente local Windows.")
    if not name and not automation_id:
        raise ValueError("Informe o nome ou AutomationId do botão.")
    if len(name) > 120 or len(automation_id) > 80:
        raise ValueError("Identificador de elemento fora do limite.")
    try:
        from pywinauto import Desktop
        win = Desktop(backend="uia").get_active()
        matches = []
        for control in win.descendants(control_type="Button"):
            info = control.element_info
            if ((automation_id and info.automation_id == automation_id) or
                (not automation_id and (info.name or "").strip() == name)):
                matches.append(control)
        if len(matches) != 1:
            raise ValueError("Botão não encontrado de forma única na janela ativa.")
        if not matches[0].is_enabled():
            raise PermissionError("O botão está desabilitado.")
        matches[0].invoke()
        return {"invoked": True, "message": "Botão acessível ativado. Verifique o resultado no aplicativo."}
    except (ValueError, PermissionError):
        raise
    except Exception as exc:
        raise RuntimeError(f"Falha na ação UI Automation: {type(exc).__name__}.") from exc


def adapter_status() -> dict:
    """Read-only availability check for FreeCAD and Arduino IDE executables."""
    import os
    targets = {
        "freecad": ("FreeCAD", env("JARVIS_FREECAD_EXE", "")),
        "arduino_ide": ("Arduino IDE", env("JARVIS_ARDUINO_IDE_EXE", "")),
    }
    result = []
    for key, (label, path) in targets.items():
        expanded = os.path.expandvars(path.strip().strip('"')) if path else ""
        result.append({"id": key, "name": label, "configured": bool(expanded),
                       "executable_exists": bool(expanded and os.path.isfile(expanded)),
                       "integration": "read-only project handoff contract",
                       "capabilities": ["project metadata", "document handoff", "status inquiry"]})
    return {"adapters": result, "notice": "Conectores não executam macros nem alteram documentos nesta versão."}
