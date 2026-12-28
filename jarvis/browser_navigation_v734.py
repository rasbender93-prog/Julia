"""Local Chromium tab navigation and form-field preview for Julia.
Only localhost CDP, HTTPS allowlisted pages, metadata-only preview; no form submission.
"""
from __future__ import annotations
from urllib.parse import urlparse
from .browser_game_agent_v733 import _host_allowed, SENSITIVE_FIELD_TERMS


def _pages():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Instale Playwright no agente local.") from exc
    pw = sync_playwright().start()
    try:
        browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9222")
        pages = [page for context in browser.contexts for page in context.pages]
        return pw, browser, pages
    except Exception:
        pw.stop()
        raise


def list_tabs() -> dict:
    pw, browser, pages = _pages()
    try:
        items = []
        for i, page in enumerate(pages[:30]):
            u = urlparse(page.url)
            items.append({"index": i, "title": (page.title() or "")[:160],
                          "host": (u.hostname or "")[:253], "https": u.scheme == "https",
                          "allowed": bool(u.hostname and _host_allowed(u.hostname))})
        return {"tabs": items, "count": len(items), "notice": "Metadados de abas locais; conteúdo não é transmitido."}
    finally:
        pw.stop()


def activate_tab(index: int, confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a seleção da aba."}
    if index < 0 or index > 29:
        raise ValueError("Índice de aba inválido.")
    pw, browser, pages = _pages()
    try:
        if index >= len(pages):
            raise ValueError("A aba não existe mais.")
        page = pages[index]
        u = urlparse(page.url)
        if u.scheme != "https" or not u.hostname or not _host_allowed(u.hostname):
            raise PermissionError("A aba não pertence a um domínio HTTPS autorizado.")
        page.bring_to_front()
        return {"activated": True, "index": index, "title": (page.title() or "")[:160]}
    finally:
        pw.stop()


def navigate_tab(index: int, url: str, confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a navegação para o novo endereço."}
    if index < 0 or index > 29 or len(url) > 2048:
        raise ValueError("Índice ou URL fora dos limites.")
    u = urlparse(url)
    if u.scheme != "https" or not u.hostname or u.username or u.password or not _host_allowed(u.hostname):
        raise PermissionError("Destino deve ser HTTPS e pertencer à lista de domínios autorizados.")
    pw, browser, pages = _pages()
    try:
        if index >= len(pages):
            raise ValueError("A aba não existe mais.")
        pages[index].goto(url, wait_until="domcontentloaded", timeout=15000)
        return {"navigated": True, "index": index, "host": u.hostname}
    finally:
        pw.stop()


def preview_form(index: int = 0) -> dict:
    if index < 0 or index > 29:
        raise ValueError("Índice de aba inválido.")
    pw, browser, pages = _pages()
    try:
        if index >= len(pages):
            raise ValueError("A aba não existe.")
        page = pages[index]
        u = urlparse(page.url)
        if u.scheme != "https" or not u.hostname or not _host_allowed(u.hostname):
            raise PermissionError("A aba ativa não pertence a um domínio HTTPS autorizado.")
        fields = page.locator("input, textarea, select").evaluate_all("els => els.slice(0,80).map((e,i) => ({index:i,tag:e.tagName.toLowerCase(),type:(e.type||'').toLowerCase(),label:(e.labels&&Array.from(e.labels).map(x=>x.innerText).join(' ').trim())||e.getAttribute('aria-label')||e.getAttribute('placeholder')||'',name:e.name||'',required:!!e.required,disabled:!!e.disabled}))")
        safe = []
        for f in fields:
            label = str(f.get("label", ""))[:120]
            sensitive = any(term in (label + " " + str(f.get("name", ""))).lower() for term in SENSITIVE_FIELD_TERMS)
            safe.append({"index": f["index"], "tag": f["tag"], "type": f["type"],
                         "label": label or "Campo sem rótulo", "required": f["required"],
                         "disabled": f["disabled"], "sensitive": sensitive,
                         "fillable": not sensitive and not f["disabled"] and f["tag"] in {"input", "textarea"} and f["type"] in {"text", "search", "url", "tel", ""}})
        return {"index": index, "host": u.hostname, "fields": safe,
                "notice": "Prévia de metadados. Valores atuais não são lidos; campos sensíveis ficam bloqueados."}
    finally:
        pw.stop()


def fill_previewed_fields(index: int, fields: list[dict], confirmed: bool) -> dict:
    if not confirmed:
        return {"approval_required": True, "message": "Revise a prévia e confirme o preenchimento do rascunho."}
    if not fields or len(fields) > 20:
        raise ValueError("Informe de 1 a 20 campos.")
    preview = preview_form(index)
    by_index = {f["index"]: f for f in preview["fields"]}
    for item in fields:
        i = item.get("index")
        value = str(item.get("value", ""))
        if not isinstance(i, int) or i not in by_index or not by_index[i]["fillable"]:
            raise PermissionError("Campo não permitido ou não consta na prévia atual.")
        if len(value) > 1000:
            raise ValueError("Valor de campo excede 1000 caracteres.")
    pw, browser, pages = _pages()
    try:
        if index >= len(pages):
            raise ValueError("A aba não existe mais.")
        page = pages[index]
        u = urlparse(page.url)
        if u.scheme != "https" or not u.hostname or not _host_allowed(u.hostname):
            raise PermissionError("Domínio não autorizado.")
        elements = page.locator("input, textarea, select")
        filled = []
        for item in fields:
            i = item["index"]
            el = elements.nth(i)
            meta = el.evaluate("e => ({tag:e.tagName.toLowerCase(),type:(e.type||'').toLowerCase(),name:e.name||'',label:(e.labels&&Array.from(e.labels).map(x=>x.innerText).join(' ').trim())||e.getAttribute('aria-label')||e.getAttribute('placeholder')||''})")
            tag, typ = meta["tag"], meta["type"]
            sensitive = any(term in (meta["label"] + " " + meta["name"]).lower() for term in SENSITIVE_FIELD_TERMS)
            if sensitive or tag not in {"input", "textarea"} or typ not in {"", "text", "search", "url", "tel"}:
                raise PermissionError("O campo mudou, é sensível ou não é um campo de texto permitido.")
            el.fill(str(item["value"]))
            filled.append(i)
        return {"filled_indices": filled, "submitted": False,
                "message": "Rascunho preenchido. Nenhum formulário foi enviado."}
    finally:
        pw.stop()
