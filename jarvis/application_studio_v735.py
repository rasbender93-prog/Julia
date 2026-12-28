"""JARVIS 7.35 — supervised FreeCAD and Arduino IDE workflows.

FreeCAD operations are generated as constrained macros and require approval.
Arduino sketches are compile-only: no upload, flashing, shell command, or board control.
"""
from __future__ import annotations
import os, re, json, shutil, subprocess, platform
from pathlib import Path
from .config import ROOT, env

def _workspace() -> Path:
    raw = env("JARVIS_PROJECTS_DIR", str(ROOT / "projects"))
    p = Path(os.path.expandvars(raw)).expanduser().resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p

def _inside_workspace(value: str) -> Path:
    if not value or len(value) > 500:
        raise ValueError("Caminho ausente ou muito longo.")
    p = Path(os.path.expandvars(value)).expanduser().resolve()
    root = _workspace()
    try: p.relative_to(root)
    except ValueError: raise PermissionError("O caminho precisa estar dentro de JARVIS_PROJECTS_DIR.")
    return p

def _configured_exe(key: str) -> Path:
    raw = env(key, "")
    if not raw: raise RuntimeError(f"Configure {key} no .env.")
    p = Path(os.path.expandvars(raw.strip().strip('"'))).expanduser()
    if not p.is_file(): raise RuntimeError(f"Executável configurado não encontrado: {key}.")
    return p.resolve()

def freecad_status() -> dict:
    raw = env("JARVIS_FREECAD_EXE", "")
    p = Path(os.path.expandvars(raw.strip().strip('"'))).expanduser() if raw else None
    return {"configured": bool(raw), "available": bool(p and p.is_file()),
            "platform": platform.system(), "workspace": str(_workspace()),
            "mode": "abrir projeto e gerar macros CAD restritas"}

def list_freecad_projects() -> dict:
    root = _workspace()
    files = []
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".fcstd", ".fcstd1"}:
            try: files.append({"name": p.name, "path": str(p), "bytes": p.stat().st_size})
            except OSError: pass
        if len(files) >= 100: break
    return {"workspace": str(root), "projects": files}

def open_freecad_project(path: str, confirmed: bool) -> dict:
    if not confirmed: return {"approval_required": True, "message": "Confirme a abertura do projeto FreeCAD."}
    if platform.system() != "Windows": raise RuntimeError("A abertura operacional do FreeCAD requer o agente Windows.")
    p = _inside_workspace(path)
    if not p.is_file() or p.suffix.lower() != ".fcstd": raise ValueError("Selecione um arquivo .FCStd existente.")
    exe = _configured_exe("JARVIS_FREECAD_EXE")
    subprocess.Popen([str(exe), str(p)], shell=False, close_fds=True)
    return {"opened": True, "project": p.name, "message": "Solicitação de abertura enviada ao FreeCAD."}

def _macro_text(operation: str, params: dict, output: Path) -> str:
    # Only fixed operations and numeric dimensions; never interpolate user Python.
    if operation not in {"create_box", "create_cylinder"}:
        raise ValueError("Operação CAD não permitida.")
    def num(k, default):
        v = params.get(k, default)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not (0.1 <= float(v) <= 10000):
            raise ValueError(f"Dimensão inválida: {k}.")
        return float(v)
    target_literal = repr(str(output))
    common = 'import FreeCAD as App\nimport Part\ndoc = App.newDocument("Julia_Supervised")\n'
    if operation == "create_box":
        a,b,c = num("length",20),num("width",15),num("height",10)
        body = f'obj = doc.addObject("Part::Box", "Box")\nobj.Length = {a}\nobj.Width = {b}\nobj.Height = {c}\n'
    else:
        r,h = num("radius",8),num("height",20)
        body = f'obj = doc.addObject("Part::Cylinder", "Cylinder")\nobj.Radius = {r}\nobj.Height = {h}\n'
    tail = f'doc.recompute()\nGui.activeDocument().activeView().viewAxonometric()\nGui.activeDocument().activeView().fitAll()\ndoc.saveAs({target_literal})\n'
    return common + body + tail


def prepare_freecad_operation(operation: str, params: dict, confirmed: bool) -> dict:
    if not confirmed: return {"approval_required": True, "message": "Confirme a geração do macro CAD."}
    if not isinstance(params, dict): raise ValueError("Parâmetros inválidos.")
    root = _workspace()
    outdir = root / "Julia_CAD_Output"
    outdir.mkdir(exist_ok=True)
    stem = "Julia_" + operation
    suffix = 1
    while (outdir / f"{stem}_{suffix:03d}.FCStd").exists() or (outdir / f"{stem}_{suffix:03d}.FCMacro").exists():
        suffix += 1
    output = outdir / f"{stem}_{suffix:03d}.FCStd"
    macro = outdir / f"{stem}_{suffix:03d}.FCMacro"
    macro.write_text(_macro_text(operation, params, output), encoding="utf-8")
    return {"prepared": True, "operation": operation, "macro": str(macro),
            "expected_output": str(output), "message": "Macro restrito criado. Revise e execute no FreeCAD; nenhum macro foi executado automaticamente."}

def _arduino_root() -> Path:
    return _workspace()

def arduino_projects() -> dict:
    root = _arduino_root()
    projects=[]
    for p in root.rglob("*.ino"):
        try:
            if p.is_file() and p.stat().st_size <= 2_000_000:
                projects.append({"name":p.stem,"path":str(p.parent),"sketch":p.name,"bytes":p.stat().st_size})
        except OSError: pass
        if len(projects)>=100: break
    return {"workspace":str(root),"projects":projects,"count":len(projects)}

def arduino_organization_plan(project_path: str) -> dict:
    p = _inside_workspace(project_path)
    if not p.is_dir(): raise ValueError("Pasta do projeto não encontrada.")
    inos=list(p.glob("*.ino"))
    if len(inos)!=1: raise ValueError("A pasta deve conter exatamente um sketch .ino.")
    groups={"sketch":[x.name for x in inos],"headers":[x.name for x in p.glob("*.h")],
            "sources":[x.name for x in p.glob("*.cpp")],"data":[x.name for x in p.glob("*.json")],
            "other":[x.name for x in p.iterdir() if x.is_file() and x.suffix.lower() not in {".ino",".h",".cpp",".json"}]}
    return {"project":p.name,"path":str(p),"groups":groups,
            "proposal":"Manter o sketch principal na raiz; agrupar documentação e dados em subpastas somente após revisão manual.",
            "changed":False}

def compile_arduino_project(project_path: str, fqbn: str, confirmed: bool) -> dict:
    if not confirmed: return {"approval_required":True,"message":"Confirme a compilação (sem upload)."}
    p=_inside_workspace(project_path)
    if not p.is_dir() or len(list(p.glob("*.ino")))!=1: raise ValueError("Projeto Arduino inválido: esperado exatamente um .ino na pasta.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+",fqbn or ""):
        raise ValueError("FQBN inválido. Formato esperado: vendor:architecture:board.")
    cli=shutil.which("arduino-cli")
    if not cli: raise RuntimeError("arduino-cli não encontrado no PATH do agente local.")
    try:
        proc=subprocess.run([cli,"compile","--fqbn",fqbn,str(p)],capture_output=True,text=True,
                            timeout=180,shell=False,check=False)
    except subprocess.TimeoutExpired: raise RuntimeError("Compilação excedeu 180 segundos.")
    return {"compiled":proc.returncode==0,"returncode":proc.returncode,"project":p.name,
            "fqbn":fqbn,"stdout":proc.stdout[-12000:],"stderr":proc.stderr[-12000:],
            "message":"Compilação concluída; nenhum firmware foi enviado à placa." if proc.returncode==0 else "Compilação falhou; revise as mensagens."}


def prepare_freecad_inspection(confirmed: bool) -> dict:
    """Generate a read-only macro that exports active document metadata to JSON."""
    if not confirmed:
        return {"approval_required": True, "message": "Confirme a criação do macro de inspeção."}
    outdir = _workspace() / "Julia_CAD_Output"
    outdir.mkdir(exist_ok=True)
    index = 1
    while (outdir / f"Julia_Document_Inspection_{index:03d}.FCMacro").exists():
        index += 1
    macro = outdir / f"Julia_Document_Inspection_{index:03d}.FCMacro"
    report = outdir / f"Julia_Document_Inspection_{index:03d}.json"
    report_literal = repr(str(report))
    code = (
        "import FreeCAD as App\nimport json\n"
        "docs = []\n"
        "for name, doc in App.listDocuments().items():\n"
        "    docs.append({\"name\": name, \"label\": doc.Label, \"objects\": len(doc.Objects), \"file\": doc.FileName})\n"
        "active = App.ActiveDocument.Name if App.ActiveDocument else None\n"
        f"with open({report_literal}, \"w\", encoding=\"utf-8\") as f: json.dump({{\"active\": active, \"documents\": docs}}, f, ensure_ascii=False, indent=2)\n"
    )
    macro.write_text(code, encoding="utf-8")
    return {"prepared": True, "macro": str(macro), "report": str(report),
            "message": "Macro somente de leitura criado. Execute-o manualmente no FreeCAD e depois consulte o JSON gerado."}
