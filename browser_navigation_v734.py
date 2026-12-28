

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
            tag = el.evaluate("e => e.tagName.toLowerCase()")
            typ = (el.get_attribute("type") or "").lower()
            if tag not in {"input", "textarea"} or typ not in {"", "text", "search", "url", "tel"}:
                raise PermissionError("O campo mudou ou não é um campo de texto permitido.")
            el.fill(str(item["value"]))
            filled.append(i)
        return {"filled_indices": filled, "submitted": False,
                "message": "Rascunho preenchido. Nenhum formulário foi enviado."}
    finally:
        pw.stop()
