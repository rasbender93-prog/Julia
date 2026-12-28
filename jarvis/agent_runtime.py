"""Narrow, approval-gated runtime: execute only the repository's fixed pytest suite."""
from __future__ import annotations
import os, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
from .config import ROOT
from .database import connect, audit

ALLOWED_AGENTS={"developer","reviewer"}

def run_project_tests(task_id:str, confirmed:bool=False) -> dict:
    if not confirmed: raise PermissionError("A execução dos testes exige confirmação explícita.")
    with connect() as c:
        row=c.execute("SELECT * FROM orchestration_tasks WHERE id=?",(task_id,)).fetchone()
        if not row: raise LookupError("Tarefa não encontrada.")
        task=dict(row)
        if task["status"]!="approved": raise ValueError("A tarefa precisa estar aprovada e aguardando execução.")
        if task["assigned_to"] not in ALLOWED_AGENTS: raise PermissionError("Somente Desenvolvedor ou Revisor podem executar a suíte fixa de testes.")
        now=datetime.now(timezone.utc).isoformat()
        c.execute("UPDATE orchestration_tasks SET status='in_progress',updated_at=? WHERE id=?",(now,task_id))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",(task_id,"runtime_started","Ação fixa: python -m pytest -q tests; sem shell e sem argumentos fornecidos pelo usuário.",now))
    env={k:v for k,v in os.environ.items() if k in {"PATH","SYSTEMROOT","WINDIR","TEMP","TMP"}}
    env["PYTHONPATH"]=str(ROOT)
    try:
        proc=subprocess.run([sys.executable,"-m","pytest","-q","tests"],cwd=str(ROOT),env=env,capture_output=True,text=True,timeout=180,shell=False)
        result={"exit_code":proc.returncode,"status":"passed" if proc.returncode==0 else "failed","stdout":proc.stdout[-12000:],"stderr":proc.stderr[-4000:],"command":"python -m pytest -q tests","timeout_seconds":180}
    except subprocess.TimeoutExpired as e:
        result={"exit_code":124,"status":"timeout","stdout":(e.stdout or "")[-12000:] if isinstance(e.stdout,str) else "","stderr":"Tempo limite de 180 segundos excedido.","command":"python -m pytest -q tests","timeout_seconds":180}
    final="review" if result["status"]=="passed" else "blocked"
    now=datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("UPDATE orchestration_tasks SET status=?,updated_at=? WHERE id=?",(final,now,task_id))
        c.execute("INSERT INTO orchestration_events(task_id,event,details,created_at) VALUES(?,?,?,?)",(task_id,"runtime_finished",f"status={result['status']}; exit={result['exit_code']}",now))
        c.execute("INSERT INTO agent_runs(task_id,agent_id,action,status,exit_code,summary,created_at) VALUES(?,?,?,?,?,?,?)",(task_id,task["assigned_to"],"pytest_suite",result["status"],result["exit_code"],(result.get("stdout","")+"\n"+result.get("stderr", ""))[-16000:],now))
    audit("agent_runtime_tests",f"{task_id}: {result['status']}")
    return {"task_id":task_id,"task_status":final,**result,"note":"Isto executa somente os testes fixos do repositório; não executa instruções descritas no texto da tarefa."}
