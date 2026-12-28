"""Supervised bridge to the OpenJarvis CLI (JARVIS 7.38).

Uses a fixed executable and fixed argument structure; no shell, arbitrary tools,
code execution, or command text supplied by the client is accepted.
"""
from __future__ import annotations
import os, shutil, subprocess
from pathlib import Path

TIMEOUT_SECONDS = 90
MAX_PROMPT_CHARS = 8000

def _executable() -> str | None:
    configured = os.getenv("JARVIS_OPENJARVIS_EXE", "").strip()
    if configured:
        p = Path(configured).expanduser()
        return str(p) if p.is_file() else None
    return shutil.which("jarvis") or shutil.which("jarvis.exe")

def status() -> dict:
    exe = _executable()
    if not exe:
        return {"available": False, "executable_found": False,
                "integration": "fixed_cli_bridge", "message": "OpenJarvis CLI não encontrado. Instale e valide separadamente."}
    try:
        p = subprocess.run([exe, "--version"], capture_output=True, text=True,
                           timeout=10, shell=False, check=False)
        return {"available": p.returncode == 0, "executable_found": True,
                "version": (p.stdout or p.stderr).strip()[:200],
                "returncode": p.returncode, "integration": "fixed_cli_bridge"}
    except Exception as e:
        return {"available": False, "executable_found": True,
                "message": type(e).__name__, "integration": "fixed_cli_bridge"}

def ask(prompt: str) -> dict:
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT_CHARS:
        raise ValueError(f"A mensagem deve ter entre 1 e {MAX_PROMPT_CHARS} caracteres.")
    exe = _executable()
    if not exe:
        raise RuntimeError("OpenJarvis CLI não está instalado ou JARVIS_OPENJARVIS_EXE não aponta para um executável válido.")
    # Only the documented conversational orchestrator is exposed. No shell/tools flags.
    try:
        p = subprocess.run([exe, "ask", "--agent", "orchestrator", prompt.strip()],
                           capture_output=True, text=True, timeout=TIMEOUT_SECONDS,
                           shell=False, check=False, cwd=str(Path.home()))
    except subprocess.TimeoutExpired:
        raise TimeoutError("OpenJarvis excedeu o limite de 90 segundos.")
    output = (p.stdout or "").strip()
    error = (p.stderr or "").strip()
    if p.returncode != 0:
        return {"ok": False, "returncode": p.returncode,
                "error": error[-1500:] or "Falha ao consultar OpenJarvis."}
    return {"ok": True, "response": output[-20000:], "engine": "OpenJarvis orchestrator"}
