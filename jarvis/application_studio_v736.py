"""JARVIS 7.36 — structured CAD, Arduino diagnostics and operational task memory."""
from __future__ import annotations
import os, re, json, shutil, subprocess, platform, uuid, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from .config import ROOT, env
from .database import connect

def _now(): return datetime.now(timezone.utc).isoformat()
def _workspace() -> Path:
    raw=env("JARVIS_PROJECTS_DIR",str(ROOT/"projects"))
    p=Path(os.path.expandvars(raw)).expanduser().resolve();p.mkdir(parents=True,exist_ok=True);return p
def _inside(value: str) -> Path:
    if not value or len(value)>500: raise ValueError("Caminho ausente ou inválido.")
    p=Path(os.path.expandvars(value)).expanduser().resolve()
    try:p.relative_to(_workspace())
    except ValueError:raise PermissionError("Caminho fora de JARVIS_PROJECTS_DIR.")
    return p
def _write_unique(folder:Path,stem:str,suffix:str)->Path:
    i=1
    while (folder/f"{stem}_{i:03d}{suffix}").exists():i+=1
    return folder/f"{stem}_{i:03d}{suffix}"

def freecad_document_inspection(confirmed:bool)->dict:
    if not confirmed:return {"approval_required":True}
    folder=_workspace()/"Julia_CAD_Output";folder.mkdir(exist_ok=True)
    macro=_write_unique(folder,"Julia_Structured_Inspection",".FCMacro")
    report=macro.with_suffix(".json")
    # Macro is read-only: traverses objects, properties, links, groups and expression bindings.
    report_lit=repr(str(report))
    lines=[
      "import FreeCAD as App, json",
      "docs=[]",
      "for name, doc in App.listDocuments().items():",
      "    objects=[]",
      "    for obj in doc.Objects:",
      "        props={}",
      "        for prop in obj.PropertiesList:",
      "            try:",
      "                val=getattr(obj, prop)",
      "                if isinstance(val,(str,int,float,bool)) or val is None: props[prop]=val",
      "                elif hasattr(val,'Value') and isinstance(val.Value,(int,float)): props[prop]=val.Value",
      "                elif isinstance(val,(list,tuple)) and len(val)<100: props[prop]=[str(x)[:160] for x in val]",
      "                else: props[prop]=str(val)[:240]",
      "            except Exception: props[prop]='<indisponível>'",
      "        try: children=[x.Name for x in obj.Group]",
      "        except Exception: children=[]",
      "        try: links=[x.Name for x in obj.OutList]",
      "        except Exception: links=[]",
      "        try: expressions=[str(x) for x in obj.ExpressionEngine]",
      "        except Exception: expressions=[]",
      "        objects.append({'name':obj.Name,'label':obj.Label,'type':obj.TypeId,'properties':props,'group_children':children,'dependencies':links,'expressions':expressions})",
      "    docs.append({'name':name,'label':doc.Label,'file':doc.FileName,'active':bool(App.ActiveDocument and App.ActiveDocument.Name==name),'objects':objects})",
      f"with open({report_lit},'w',encoding='utf-8') as f: json.dump({{'documents':docs}},f,ensure_ascii=False,indent=2,default=str)"
    ]
    macro.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return {"prepared":True,"macro":str(macro),"report":str(report),"scope":"documentos, objetos, propriedades simples, árvore de grupos, dependências e expressões; somente leitura"}

def _safe_num(v,key):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not 0.1<=float(v)<=10000:raise ValueError(f"Parâmetro inválido: {key}")
    return float(v)
def prepare_cad_change(object_name:str,operation:str,parameters:dict,confirmed:bool)->dict:
    if not confirmed:return {"approval_required":True}
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}",object_name or ""):raise ValueError("Nome interno do objeto inválido.")
    allowed={"box_dimensions":{"Length","Width","Height"},"cylinder_dimensions":{"Radius","Height"}}
    if operation not in allowed or not isinstance(parameters,dict) or not parameters or not set(parameters).issubset(allowed[operation]):raise ValueError("Operação/propriedades não permitidas.")
    values={k:_safe_num(v,k) for k,v in parameters.items()}
    folder=_workspace()/"Julia_CAD_Output";folder.mkdir(exist_ok=True)
    preview=_write_unique(folder,"Julia_CAD_Preview",".FCMacro")
    apply=_write_unique(folder,"Julia_CAD_Apply",".FCMacro")
    report=preview.with_suffix(".json")
    # Read-only preview macro exports current values and proposed values; no mutation.
    assignments=", ".join(f"{k!r}: {v}" for k,v in values.items())
    preview.write_text(
      "import FreeCAD as App, json\n"
      f"obj=App.ActiveDocument.getObject({object_name!r}) if App.ActiveDocument else None\n"
      "if obj is None: raise RuntimeError('Objeto não encontrado no documento ativo')\n"
      f"props={list(values.keys())!r}\n"
      "before={k:getattr(obj,k) for k in props}\n"
      f"after={{{assignments}}}\n"
      f"with open({repr(str(report))},'w',encoding='utf-8') as f: json.dump({{'object':obj.Name,'before':before,'proposed':after}},f,default=str,indent=2)\n",encoding="utf-8")
    apply_lines=["import FreeCAD as App",f"obj=App.ActiveDocument.getObject({object_name!r}) if App.ActiveDocument else None","if obj is None: raise RuntimeError('Objeto não encontrado')"]
    for k,v in values.items():apply_lines.append(f"obj.{k}={v}")
    apply_lines += ["App.ActiveDocument.recompute()","Gui.activeDocument().activeView().fitAll()"]
    apply.write_text("\n".join(apply_lines)+"\n",encoding="utf-8")
    return {"prepared":True,"preview_macro":str(preview),"preview_report":str(report),"approved_apply_macro":str(apply),"changes":values,"warning":"Execute primeiro o macro de pré-visualização; confira o JSON. O macro de aplicação altera o documento em memória, mas não salva o arquivo. Salvar permanece manual."}

def prepare_sketch(kind:str,dimensions:dict,confirmed:bool)->dict:
    if not confirmed:return {"approval_required":True}
    if kind not in {"rectangle","circle"}:raise ValueError("Esboço permitido: rectangle ou circle.")
    if not isinstance(dimensions,dict):raise ValueError("Dimensões inválidas.")
    folder=_workspace()/"Julia_CAD_Output";folder.mkdir(exist_ok=True)
    macro=_write_unique(folder,"Julia_Sketch",".FCMacro")
    if kind=="rectangle":
        w=_safe_num(dimensions.get("width"),"width");h=_safe_num(dimensions.get("height"),"height")
        geom=f"sk.addGeometry(Part.LineSegment(App.Vector(0,0,0),App.Vector({w},0,0)),False)\nsk.addGeometry(Part.LineSegment(App.Vector({w},0,0),App.Vector({w},{h},0)),False)\nsk.addGeometry(Part.LineSegment(App.Vector({w},{h},0),App.Vector(0,{h},0)),False)\nsk.addGeometry(Part.LineSegment(App.Vector(0,{h},0),App.Vector(0,0,0)),False)"
    else:
        r=_safe_num(dimensions.get("radius"),"radius");geom=f"sk.addGeometry(Part.Circle(App.Vector(0,0,0),App.Vector(0,0,1),{r}),False)"
    macro.write_text("import FreeCAD as App, Part, Sketcher\n"
       "doc=App.ActiveDocument or App.newDocument('Julia_Sketch')\n"
       "sk=doc.addObject('Sketcher::SketchObject','Julia_Sketch')\n"+geom+
       "\ndoc.recompute()\nGui.activeDocument().activeView().viewAxonometric()\nGui.activeDocument().activeView().fitAll()\n",encoding="utf-8")
    return {"prepared":True,"macro":str(macro),"kind":kind,"message":"Macro de esboço criado; execute manualmente no FreeCAD. Não salva automaticamente."}

def arduino_open_project(project_path:str,confirmed:bool)->dict:
    if not confirmed:return {"approval_required":True}
    p=_inside(project_path)
    if not p.is_dir() or len(list(p.glob("*.ino")))!=1:raise ValueError("Projeto deve conter exatamente um .ino.")
    raw=env("JARVIS_ARDUINO_IDE_EXE","")
    exe=Path(os.path.expandvars(raw.strip().strip('"'))).expanduser() if raw else None
    if platform.system()!="Windows" or not exe or not exe.is_file():raise RuntimeError("Configure JARVIS_ARDUINO_IDE_EXE no agente Windows.")
    subprocess.Popen([str(exe),str(p)],shell=False,close_fds=True)
    return {"opened":True,"project":p.name}
def arduino_source_preview(project_path:str)->dict:
    p=_inside(project_path)
    if not p.is_dir():raise ValueError("Pasta inexistente.")
    files=[]
    for f in sorted(p.iterdir()):
        if f.is_file() and f.suffix.lower() in {".ino",".h",".hpp",".cpp",".c"} and f.stat().st_size<=300_000:
            files.append({"name":f.name,"content":f.read_text(encoding="utf-8",errors="replace")[:30000]})
    return {"project":p.name,"files":files,"read_only":True}
def arduino_library_analysis(project_path:str)->dict:
    p=_inside(project_path)
    if not p.is_dir():raise ValueError("Pasta inexistente.")
    includes=set()
    for f in p.glob("*"):
        if f.suffix.lower() in {".ino",".h",".hpp",".cpp"} and f.is_file() and f.stat().st_size<500_000:
            txt=f.read_text(encoding="utf-8",errors="ignore")
            includes.update(re.findall(r"^\s*#\s*include\s*[<\"]([^>\"]+)[>\"]",txt,re.M))
    builtin={"Arduino.h","Wire.h","SPI.h","EEPROM.h","Servo.h"}
    external=sorted(x for x in includes if x not in builtin)
    cli=shutil.which("arduino-cli")
    installed=[]
    if cli:
        try:
            r=subprocess.run([cli,"lib","list","--format","json"],capture_output=True,text=True,timeout=30,shell=False)
            if r.returncode==0:
                data=json.loads(r.stdout or "{}")
                for item in data.get("installed_libraries",[]):installed.append(item.get("name",""))
        except Exception:pass
    known={x.lower() for x in installed}
    return {"includes":sorted(includes),"external_headers":external,"installed_libraries":installed,
            "review_needed":[x for x in external if Path(x).stem.lower() not in known],
            "note":"Heurística por cabeçalhos; nomes de bibliotecas podem não coincidir. Nenhuma instalação ou alteração foi feita."}
def arduino_compile_diagnostics(project_path:str,fqbn:str,confirmed:bool)->dict:
    from .application_studio_v735 import compile_arduino_project
    result=compile_arduino_project(project_path,fqbn,confirmed)
    combined=(result.get("stdout","")+"\n"+result.get("stderr",""))
    diagnostics=[]
    for line in combined.splitlines():
        if re.search(r"\b(error|warning|fatal)\b",line,re.I):
            diagnostics.append({"severity":"error" if re.search(r"\b(error|fatal)\b",line,re.I) else "warning","message":line[:500]})
    result["diagnostics"]=diagnostics[:100]
    return result

def init_operational_memory():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS operational_tasks(
        id TEXT PRIMARY KEY,title TEXT NOT NULL,goal TEXT NOT NULL,status TEXT NOT NULL,
        current_app TEXT NOT NULL,context_json TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS operational_events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,task_id TEXT NOT NULL,event_type TEXT NOT NULL,
        app TEXT NOT NULL,summary TEXT NOT NULL,artifact TEXT NOT NULL,metadata_json TEXT NOT NULL,
        created_at TEXT NOT NULL,FOREIGN KEY(task_id) REFERENCES operational_tasks(id))""")
        c.commit()
def create_operational_task(title:str,goal:str)->dict:
    title=(title or "").strip();goal=(goal or "").strip()
    if not title or len(title)>160 or len(goal)>3000:raise ValueError("Título/objetivo inválido.")
    init_operational_memory();tid=uuid.uuid4().hex[:16];now=_now()
    with connect() as c:
        c.execute("INSERT INTO operational_tasks VALUES(?,?,?,?,?,?,?,?)",(tid,title,goal,"active","JARVIS","{}",now,now));c.commit()
    return get_operational_task(tid)
def get_operational_task(task_id:str)->dict:
    init_operational_memory()
    with connect() as c:
        row=c.execute("SELECT * FROM operational_tasks WHERE id=?",(task_id,)).fetchone()
        if not row:raise ValueError("Tarefa não encontrada.")
        events=c.execute("SELECT * FROM operational_events WHERE task_id=? ORDER BY id",(task_id,)).fetchall()
    return {"task":dict(row),"context":json.loads(row["context_json"]),"events":[{**dict(e),"metadata":json.loads(e["metadata_json"])} for e in events]}
def add_operational_event(task_id:str,event_type:str,app:str,summary:str,artifact:str="",metadata:dict|None=None)->dict:
    if event_type not in {"checkpoint","decision","artifact","handoff","result","note"}:raise ValueError("Tipo de evento inválido.")
    if app not in {"FreeCAD","Arduino IDE","Browser","Research","JARVIS"}:raise ValueError("Aplicativo não reconhecido.")
    if not summary or len(summary)>3000 or len(artifact)>1000:raise ValueError("Resumo ou artefato inválido.")
    metadata=metadata or {}
    if not isinstance(metadata,dict):raise ValueError("Metadados inválidos.")
    now=_now()
    with connect() as c:
        if not c.execute("SELECT 1 FROM operational_tasks WHERE id=?",(task_id,)).fetchone():raise ValueError("Tarefa não encontrada.")
        c.execute("INSERT INTO operational_events(task_id,event_type,app,summary,artifact,metadata_json,created_at) VALUES(?,?,?,?,?,?,?)",
                  (task_id,event_type,app,summary,artifact,json.dumps(metadata,ensure_ascii=False)[:12000],now))
        c.execute("UPDATE operational_tasks SET current_app=?,updated_at=? WHERE id=?",(app,now,task_id));c.commit()
    return get_operational_task(task_id)
def update_operational_task(task_id:str,status:str|None=None,context:dict|None=None)->dict:
    if status is not None and status not in {"active","paused","completed","cancelled"}:raise ValueError("Estado inválido.")
    with connect() as c:
        row=c.execute("SELECT context_json FROM operational_tasks WHERE id=?",(task_id,)).fetchone()
        if not row:raise ValueError("Tarefa não encontrada.")
        old=json.loads(row["context_json"]);old.update(context or {})
        c.execute("UPDATE operational_tasks SET status=COALESCE(?,status),context_json=?,updated_at=? WHERE id=?",
                  (status,json.dumps(old,ensure_ascii=False)[:20000],_now(),task_id));c.commit()
    return get_operational_task(task_id)


def read_freecad_inspection(report_path:str)->dict:
    p=_inside(report_path)
    if p.suffix.lower()!=".json" or not p.is_file() or p.stat().st_size>5_000_000:
        raise ValueError("Relatório JSON inexistente ou fora do limite.")
    data=json.loads(p.read_text(encoding="utf-8"))
    return data

def read_cad_preview(report_path:str)->dict:
    return read_freecad_inspection(report_path)
