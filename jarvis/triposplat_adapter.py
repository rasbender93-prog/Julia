"""Optional local TripoSplat inference adapter.

The upstream MIT project is not vendored. JARVIS invokes a separately cloned,
user-installed checkout through a small fixed wrapper and requires explicit
confirmation. Input images and outputs stay in the local workspace.
"""
from __future__ import annotations
import os, re, subprocess, sys
from pathlib import Path
from .config import ROOT, env

COUNTS = {32768, 65536, 131072, 262144}


def _path(key: str) -> Path | None:
    value = env(key, "").strip()
    return Path(value).expanduser().resolve() if value else None


def configuration() -> dict:
    repo = _path("JARVIS_TRIPOSPLAT_REPO_DIR")
    files = {
        "flow_model": _path("JARVIS_TRIPOSPLAT_CKPT_PATH"),
        "decoder": _path("JARVIS_TRIPOSPLAT_DECODER_PATH"),
        "dinov3": _path("JARVIS_TRIPOSPLAT_DINOV3_PATH"),
        "vae_encoder": _path("JARVIS_TRIPOSPLAT_VAE_PATH"),
        "background_removal": _path("JARVIS_TRIPOSPLAT_RMBG_PATH"),
    }
    missing = []
    if not repo or not (repo / "triposplat.py").is_file():
        missing.append("checkout TripoSplat (triposplat.py)")
    for label, path in files.items():
        if not path or not path.is_file():
            missing.append(f"checkpoint {label}")
    wrapper = ROOT / "jarvis" / "scripts" / "run_triposplat.py"
    return {
        "enabled": not missing,
        "repo_present": bool(repo and (repo / "triposplat.py").is_file()),
        "checkpoints_present": all(p and p.is_file() for p in files.values()),
        "missing": missing,
        "device": env("JARVIS_TRIPOSPLAT_DEVICE", "cuda"),
        "allowed_gaussian_counts": sorted(COUNTS),
        "output_formats": ["ply", "splat"],
        "wrapper_present": wrapper.is_file(),
        "note": "Gera Gaussian splats (.ply/.splat), não malha CAD/STL/STEP. Requer PyTorch, checkpoints e hardware compatível.",
    }


def run(input_path: str, output_dir: str, count: int = 65536, output_format: str = "ply", confirmed: bool = False) -> dict:
    if not confirmed:
        raise PermissionError("Confirmação explícita necessária para iniciar inferência local.")
    if count not in COUNTS:
        raise ValueError("Quantidade de Gaussianas fora da lista permitida.")
    if output_format not in {"ply", "splat"}:
        raise ValueError("Formato de saída inválido.")
    cfg = configuration()
    if not cfg["enabled"]:
        raise RuntimeError("TripoSplat não está pronto: " + ", ".join(cfg["missing"]))
    repo = _path("JARVIS_TRIPOSPLAT_REPO_DIR")
    source = Path(input_path).resolve()
    workspace = (ROOT / "media_workspace").resolve()
    if not source.is_file() or workspace not in source.parents:
        raise ValueError("A imagem de entrada deve estar dentro de media_workspace.")
    out = Path(output_dir).resolve()
    if workspace not in out.parents:
        raise ValueError("A pasta de saída deve estar dentro de media_workspace.")
    out.mkdir(parents=True, exist_ok=True)
    wrapper = ROOT / "jarvis" / "scripts" / "run_triposplat.py"
    env_vars = os.environ.copy()
    env_vars.update({
        "JARVIS_TS_REPO": str(repo),
        "JARVIS_TS_FLOW": str(_path("JARVIS_TRIPOSPLAT_CKPT_PATH")),
        "JARVIS_TS_DECODER": str(_path("JARVIS_TRIPOSPLAT_DECODER_PATH")),
        "JARVIS_TS_DINO": str(_path("JARVIS_TRIPOSPLAT_DINOV3_PATH")),
        "JARVIS_TS_VAE": str(_path("JARVIS_TRIPOSPLAT_VAE_PATH")),
        "JARVIS_TS_RMBG": str(_path("JARVIS_TRIPOSPLAT_RMBG_PATH")),
        "JARVIS_TS_DEVICE": env("JARVIS_TRIPOSPLAT_DEVICE", "cuda"),
    })
    cmd = [sys.executable, str(wrapper), "--input", str(source), "--output", str(out),
           "--count", str(count), "--format", output_format]
    timeout = int(env("JARVIS_TRIPOSPLAT_TIMEOUT_SECONDS", "1800"))
    timeout = max(60, min(timeout, 3600))
    result = subprocess.run(cmd, cwd=str(repo), env=env_vars, capture_output=True, text=True, timeout=timeout, shell=False)
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "Inferência falhou")[-1500:])
    expected = out / ("output.ply" if output_format == "ply" else "output.splat")
    if not expected.is_file():
        raise RuntimeError("O processo terminou sem produzir o arquivo esperado.")
    return {"output": str(expected), "format": output_format, "gaussian_count": count,
            "log": (result.stdout or "")[-1200:]}
