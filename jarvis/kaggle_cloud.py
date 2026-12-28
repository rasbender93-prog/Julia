"""Integração opcional e supervisionada com Kaggle Notebooks via CLI oficial."""
import json
import re
import shutil
import subprocess
from pathlib import Path
from .config import ROOT
from .database import audit

JOB_ROOT = ROOT / "kaggle_jobs"
SLUG_RE = re.compile(r"^[a-z0-9-]{3,40}$")


def cli_status():
    cli = shutil.which("kaggle")
    if not cli:
        return {"installed": False, "authenticated": False,
                "message": "Kaggle CLI não encontrado. Instale com: pip install kaggle"}
    try:
        p = subprocess.run([cli, "--version"], capture_output=True, text=True, timeout=15)
        version = (p.stdout or p.stderr).strip()
    except Exception as exc:
        version = f"Não foi possível consultar versão: {type(exc).__name__}"
    # A verificação de autenticação não imprime nem lê o conteúdo das credenciais.
    auth = (Path.home() / ".kaggle" / "kaggle.json").exists() or bool(__import__('os').environ.get("KAGGLE_API_TOKEN"))
    return {"installed": True, "authenticated_hint": auth, "version": version,
            "message": "Credenciais detectadas localmente." if auth else "Configure as credenciais no CLI do Kaggle; o JARVIS não solicita nem armazena sua chave."}


def prepare_job(username: str, slug: str, accelerator: str = "none"):
    if not re.fullmatch(r"[A-Za-z0-9_-]{2,40}", username or ""):
        raise ValueError("Nome de usuário Kaggle inválido.")
    if not SLUG_RE.fullmatch(slug or ""):
        raise ValueError("Identificador do notebook deve ter 3–40 caracteres: letras minúsculas, números e hífens.")
    if accelerator not in {"none", "gpu"}:
        raise ValueError("Acelerador não permitido nesta versão.")
    folder = JOB_ROOT / slug
    folder.mkdir(parents=True, exist_ok=True)
    script = '''import json, os, platform, time\nfrom pathlib import Path\nimport psutil\nreport = {"platform": platform.platform(), "python": platform.python_version(), "cpu_count": os.cpu_count(), "ram_gb": round(psutil.virtual_memory().total / 1024**3, 2), "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}\ntry:\n import torch\n report["torch"] = torch.__version__\n report["cuda_available"] = torch.cuda.is_available()\n if torch.cuda.is_available(): report["gpu"] = torch.cuda.get_device_name(0)\nexcept Exception as e: report["torch_check"] = type(e).__name__\nPath("/kaggle/working/jarvis_cloud_report.json").write_text(json.dumps(report, indent=2))\nprint(json.dumps(report, indent=2))\n'''
    (folder / "main.py").write_text(script, encoding="utf-8")
    metadata = {"id": f"{username}/{slug}", "title": "JARVIS Cloud Resource Check", "code_file": "main.py", "language": "python", "kernel_type": "script", "is_private": True, "enable_gpu": accelerator == "gpu", "enable_internet": False, "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
    (folder / "kernel-metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    audit("kaggle_prepare", f"Notebook diagnóstico preparado: {username}/{slug}; GPU={accelerator == 'gpu'}")
    return {"kernel": f"{username}/{slug}", "folder": str(folder), "accelerator": accelerator,
            "message": "Notebook diagnóstico pronto. O envio só ocorre após confirmação explícita."}


def submit_job(username: str, slug: str, confirmed: bool):
    if not confirmed:
        return {"approval_required": True, "message": "Confirme o envio do notebook diagnóstico ao Kaggle. Isso consumirá a quota disponível na sua conta."}
    if not SLUG_RE.fullmatch(slug or "") or not re.fullmatch(r"[A-Za-z0-9_-]{2,40}", username or ""):
        raise ValueError("Identificador inválido.")
    cli = shutil.which("kaggle")
    if not cli:
        raise RuntimeError("Kaggle CLI não instalado. Execute: pip install kaggle")
    folder = JOB_ROOT / slug
    meta = folder / "kernel-metadata.json"
    if not meta.exists():
        raise FileNotFoundError("Prepare o notebook antes de enviá-lo.")
    p = subprocess.run([cli, "kernels", "push", "-p", str(folder), "--timeout", "3600"], capture_output=True, text=True, timeout=120)
    audit("kaggle_submit", f"Envio {username}/{slug}; código={p.returncode}")
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout or "Falha no envio")[-1800:])
    return {"approval_required": False, "submitted": True, "kernel": f"{username}/{slug}", "output": (p.stdout or "Enviado").strip()[-1800:]}


def job_status(username: str, slug: str):
    if not SLUG_RE.fullmatch(slug or "") or not re.fullmatch(r"[A-Za-z0-9_-]{2,40}", username or ""):
        raise ValueError("Identificador inválido.")
    cli = shutil.which("kaggle")
    if not cli:
        raise RuntimeError("Kaggle CLI não instalado.")
    p = subprocess.run([cli, "kernels", "status", f"{username}/{slug}"], capture_output=True, text=True, timeout=30)
    return {"returncode": p.returncode, "status": (p.stdout or p.stderr).strip()[-1800:]}


def download_output(username: str, slug: str):
    if not SLUG_RE.fullmatch(slug or "") or not re.fullmatch(r"[A-Za-z0-9_-]{2,40}", username or ""):
        raise ValueError("Identificador inválido.")
    cli = shutil.which("kaggle")
    if not cli:
        raise RuntimeError("Kaggle CLI não instalado.")
    out = JOB_ROOT / slug / "output"
    out.mkdir(parents=True, exist_ok=True)
    p = subprocess.run([cli, "kernels", "output", f"{username}/{slug}", "-p", str(out)], capture_output=True, text=True, timeout=90)
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout)[-1800:])
    report = out / "jarvis_cloud_report.json"
    data = json.loads(report.read_text(encoding="utf-8")) if report.exists() else None
    return {"downloaded": True, "report": data, "message": (p.stdout or "Saída obtida").strip()[-1200:]}
