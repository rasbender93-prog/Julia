"""Optional ecosystem adapters. Discovery only; no external side effects."""
from __future__ import annotations
import importlib.util, os
from pathlib import Path

def _configured_url(name: str) -> dict:
    value=os.getenv(name,"").strip()
    return {"configured":bool(value),"base_url":value if value else None}

def ecosystem_status() -> dict:
    def installed(module):
        return importlib.util.find_spec(module) is not None
    def path_status(name):
        raw=os.getenv(name,"").strip()
        return {"configured":bool(raw),"path_exists":Path(raw).exists() if raw else False}
    return {
      "automation": {
        "n8n": {**_configured_url("JARVIS_N8N_BASE_URL"),"mode":"approval-gated workflow orchestration",
                "execution_enabled":False,"note":"Nenhum workflow é executado por descoberta; exige credenciais e confirmação por ação."},
        "postiz": {**_configured_url("JARVIS_POSTIZ_BASE_URL"),"mode":"draft-and-schedule publishing",
                   "publishing_enabled":False,"note":"Publicação e agendamento permanecem desativados até autorização explícita."}},
      "media": {
        "yt_dlp": {"installed":installed("yt_dlp"),"mode":"authorized-media-metadata-only",
                   "download_enabled":False,"note":"Não baixa conteúdo; respeite direitos autorais, termos e permissões."}},
      "three_d": {
        "img2threejs": {**path_status("JARVIS_IMG2THREEJS_DIR"),"mode":"optional-procedural-threejs",
                        "execution_enabled":False},
        "anatomy": {"mode":"educational-isometric-illustrations","native_guidance":True,
                    "three_d_runtime":"optional-upstream","execution_enabled":False}},
      "knowledge": {
        "book_to_skill": {"mode":"local-owned-or-openly-licensed-material",
                          **path_status("JARVIS_BOOK_SKILL_DIR"),
                          "raw_text_redistribution":False},
        "deep_tutor": {"mode":"study-planning-and-explanation-patterns",
                       **path_status("JARVIS_DEEPTUTOR_DIR"),
                       "execution_enabled":False}},
      "design": {"impeccable":{"mode":"design-critique-and-audit-guidelines","native_guidance":True}},
      "security": {"strix":{"mode":"defensive-review-only","active_testing_enabled":False,
                            "note":"Sem exploração dinâmica ou testes em sistemas de terceiros."}},
      "hardware": {"gpu_unlock":{"mode":"not_integrated","reason":"Exige módulo de kernel e alterações de boot; fora do escopo desta versão."}},
      "excluded": {"automated_financial_execution": "Not integrated."}
    }
