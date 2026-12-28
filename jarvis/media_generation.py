"""Provider-neutral image/video generation adapter for JARVIS.

The OpenHiggsfield repository is used as an architectural reference only. Its
README does not declare a software license, so no upstream source is copied.
Credentials remain server-side and models must be explicitly allow-listed.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests

from .config import env


def _models(surface: str) -> list[str]:
    raw = env("JARVIS_MEDIA_IMAGE_MODELS" if surface == "image" else "JARVIS_MEDIA_VIDEO_MODELS", "")
    return [x.strip() for x in raw.split(";") if x.strip() and re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", x.strip())]


def capabilities() -> dict:
    provider = env("JARVIS_MEDIA_PROVIDER", "disabled").strip().lower()
    base = env("JARVIS_MEDIA_API_BASE_URL", "").rstrip("/")
    configured = provider == "open_higgsfield" and bool(base) and bool(env("JARVIS_MEDIA_API_KEY", ""))
    return {
        "provider": provider,
        "configured": configured,
        "enabled": configured and bool(_models("image") or _models("video")),
        "surfaces": {
            "image": {"models": _models("image"), "enabled": configured and bool(_models("image"))},
            "video": {"models": _models("video"), "enabled": configured and bool(_models("video"))},
        },
        "credential_storage": "server-side .env only; never returned to the browser",
        "reference": "OpenHiggsfield-compatible API contract; model IDs must be explicitly allow-listed",
    }


def _base_url() -> str:
    base = env("JARVIS_MEDIA_API_BASE_URL", "").strip().rstrip("/")
    if not base.startswith("https://"):
        raise ValueError("Configure uma URL HTTPS válida em JARVIS_MEDIA_API_BASE_URL.")
    return base + "/"


def submit(surface: str, model: str, prompt: str, aspect_ratio: str = "16:9", duration_seconds: int | None = None) -> dict:
    if surface not in {"image", "video"}:
        raise ValueError("Tipo de mídia inválido.")
    if model not in _models(surface):
        raise ValueError("Modelo não está na lista autorizada do JARVIS.")
    if not capabilities()["enabled"]:
        raise RuntimeError("Geração de mídia não configurada. Configure o provedor e os modelos no .env.")
    if len(prompt.strip()) < 8:
        raise ValueError("Descreva a cena com pelo menos 8 caracteres.")
    if len(prompt) > 4000:
        raise ValueError("Prompt excede 4.000 caracteres.")
    if aspect_ratio not in {"1:1", "3:2", "2:3", "4:3", "3:4", "16:9", "9:16", "21:9"}:
        raise ValueError("Proporção não permitida.")
    payload = {"model": model, "prompt": prompt.strip(), "media": [], "settings": {"aspect_ratio": aspect_ratio}}
    if surface == "video":
        if duration_seconds not in {5, 8, 10}:
            raise ValueError("Duração de vídeo permitida: 5, 8 ou 10 segundos.")
        payload["settings"]["duration"] = duration_seconds
    response = requests.post(
        urljoin(_base_url(), model),
        json=payload,
        headers={"Authorization": "Key " + env("JARVIS_MEDIA_API_KEY", ""), "Content-Type": "application/json"},
        timeout=(10, 45),
    )
    response.raise_for_status()
    data = response.json()
    request_id = data.get("request_id") or data.get("id") or data.get("task_id")
    if not request_id or not isinstance(request_id, (str, int)):
        raise RuntimeError("O provedor não retornou um identificador de tarefa reconhecido.")
    return {"id": str(request_id), "surface": surface, "model": model,
            "status": str(data.get("status", "queued")), "submitted_at": datetime.now(timezone.utc).isoformat()}


def task_status(request_id: str) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,160}", request_id):
        raise ValueError("Identificador de tarefa inválido.")
    response = requests.get(
        urljoin(_base_url(), f"requests/{request_id}/status"),
        headers={"Authorization": "Key " + env("JARVIS_MEDIA_API_KEY", "")}, timeout=(10, 30),
    )
    response.raise_for_status()
    data = response.json()
    # Return only the task status and media URLs, not arbitrary provider payloads.
    urls = []
    for key in ("url", "image_url", "video_url", "output_url"):
        value = data.get(key)
        if isinstance(value, str) and value.startswith("https://"):
            urls.append(value)
    for key in ("outputs", "assets", "images", "videos"):
        values = data.get(key)
        if isinstance(values, list):
            for item in values[:4]:
                value = item.get("url") if isinstance(item, dict) else item
                if isinstance(value, str) and value.startswith("https://"):
                    urls.append(value)
    return {"id": request_id, "status": str(data.get("status", "unknown")),
            "progress": data.get("progress") if isinstance(data.get("progress"), (int, float)) else None,
            "media_urls": list(dict.fromkeys(urls))[:4],
            "error": str(data.get("error", ""))[:500] if data.get("error") else None}
