"""JARVIS 7.33: supervised browser drafts and single-player game accessibility.

Browser form support requires a locally running Chromium with CDP on localhost:9222
and Playwright installed separately. It fills ordinary text fields only and never
submits forms. Game input is one discrete key press to an allowlisted foreground
single-player game; no macros, key holds, combos, multiplayer automation or anti-cheat interaction.
"""
from __future__ import annotations
import ipaddress
import os
import platform
import re
import webbrowser
from urllib.parse import urlparse

from .config import env
from .database import audit

BLOCKED_HOST_TERMS = {"casino", "bet", "gambling", "porn", "xxx", "adult"}
SENSITIVE_FIELD_TERMS = {
    "password", "senha", "passcode", "cpf", "documento", "identity", "identidade",
    "email", "e-mail", "telefone", "phone", "celular", "address", "endereco",
    "endereço", "birth", "nascimento", "payment", "pagamento", "card", "cartao",
    "cartão", "bank", "banco", "account", "conta", "login", "username", "usuario",
    "usuário", "health", "saude", "saúde", "medical", "medico", "médico"
}
SAFE_GAME_KEYS = {"left", "right", "up", "down", "space", "enter", "esc"}


def _host_allowed(host: str) -> bool:
    if not host or any(term in host.lower() for term in BLOCKED_HOST_TERMS):
        return False
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global:
            return False
    except ValueError:
        pass
    configured = [x.strip().lower() for x in env("JARVIS_BROWSER_ALLOWED_DOMAINS", "").split(",") if x.strip()]
    return not configured or any(host.lower() == d or host.lower().endswith("." + d) for d in configured)


def open_site(url: str, confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a abertura do site antes de continuar."}
    if len(url) > 2048:
        raise ValueError("URL muito longa.")
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Use uma URL HTTPS pública, sem credenciais embutidas.")
    if not _host_allowed(parsed.hostname):
        raise PermissionError("Domínio não permitido. Revise JARVIS_BROWSER_ALLOWED_DOMAINS.")
    opened = bool(webbrowser.open(url, new=2, autoraise=True))
    if not opened:
        raise RuntimeError("O navegador padrão não confirmou a abertura.")
    audit("browser_open", parsed.hostname)
    return {"opened": True, "host": parsed.hostname, "message": "Site solicitado ao navegador. Nenhum formulário foi enviado."}


def fill_form_draft(fields: list[dict], confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Revise os campos e confirme o preenchimento do rascunho."}
    if not fields or len(fields) > 8:
        raise ValueError("Informe de 1 a 8 campos de texto.")
    for item in fields:
        label = str(item.get("label", "")).strip()
        value = str(item.get("value", ""))
        if not label or len(label) > 80 or len(value) > 1000:
            raise ValueError("Rótulo ou valor fora do limite permitido.")
        if any(term in label.lower() for term in SENSITIVE_FIELD_TERMS):
            raise PermissionError(f"Campo sensível bloqueado: {label}.")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Preenchimento requer Playwright instalado no agente local.") from exc
    # Only connect to a locally exposed browser; never launch a remote browser.
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        pages = [page for context in browser.contexts for page in context.pages]
        if not pages:
            raise RuntimeError("Nenhuma aba disponível no navegador local.")
        page = pages[0]
        host = urlparse(page.url).hostname or ""
        if urlparse(page.url).scheme != "https" or not _host_allowed(host):
            raise PermissionError("A aba ativa não está em um domínio HTTPS autorizado.")
        filled = []
        for item in fields:
            label, value = str(item["label"]).strip(), str(item["value"])
            locator = page.get_by_label(label, exact=True)
            if locator.count() != 1:
                raise ValueError(f"Campo não encontrado de forma única: {label}.")
            typ = locator.get_attribute("type") or "text"
            tag = locator.evaluate("el => el.tagName.toLowerCase()")
            if typ.lower() not in {"text", "search", "url", "tel"} or tag not in {"input", "textarea"}:
                raise PermissionError(f"Tipo de campo não permitido: {label}.")
            locator.fill(value)
            filled.append(label)
    audit("browser_form_draft", f"Campos preenchidos={len(filled)}; valores omitidos do log")
    return {"filled_fields": filled, "submitted": False,
            "message": "Rascunho preenchido. Julia não enviou o formulário; revise no navegador."}


def allowed_games() -> dict:
    result = {}
    for entry in env("JARVIS_ALLOWED_SINGLEPLAYER_GAMES", "").split(";"):
        if "=" in entry:
            name, path = entry.split("=", 1)
            if name.strip() and path.strip():
                result[name.strip().lower()] = os.path.expandvars(path.strip().strip('"'))
    return result


def list_games() -> dict:
    return {"games": [{"id": k, "name": k} for k in sorted(allowed_games())],
            "scope": "somente jogos próprios/offline de lógica, simulação ou uso educacional"}


def press_game_key(game_id: str, key: str, confirmed: bool, offline_single_player: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme o comando de acessibilidade antes de pressionar a tecla."}
    if not offline_single_player:
        raise PermissionError("Somente jogos próprios, offline e para um jogador.")
    if platform.system() != "Windows":
        raise RuntimeError("Controle de jogo disponível somente no agente local Windows.")
    game = allowed_games().get(game_id.strip().lower())
    if not game or not os.path.isfile(game):
        raise PermissionError("Jogo não autorizado ou caminho inexistente.")
    key = key.strip().lower()
    if key not in SAFE_GAME_KEYS:
        raise ValueError("Tecla não permitida. Use setas, espaço, Enter ou Esc.")
    import ctypes
    from ctypes import wintypes
    hwnd = ctypes.windll.user32.GetForegroundWindow()
    pid = wintypes.DWORD()
    ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid.value)
    if not handle:
        raise RuntimeError("Não foi possível verificar o aplicativo em primeiro plano.")
    try:
        buf = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(buf))
        if not ctypes.windll.kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            raise RuntimeError("Não foi possível identificar o aplicativo em primeiro plano.")
        actual = os.path.normcase(os.path.abspath(buf.value))
        expected = os.path.normcase(os.path.abspath(game))
        if actual != expected:
            raise PermissionError("O jogo autorizado não está em primeiro plano.")
    finally:
        ctypes.windll.kernel32.CloseHandle(handle)
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.press(key)  # single discrete event; never holds or repeats
    audit("game_accessibility_key", f"game={game_id}; key={key}")
    return {"executed": True, "game": game_id, "key": key,
            "message": "Um comando discreto de acessibilidade foi enviado ao jogo autorizado."}
