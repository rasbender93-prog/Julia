import sqlite3
import pytest
from jarvis import julia_workspace_v740 as mod

def setup_db(monkeypatch,tmp_path):
 db=tmp_path/'v740.sqlite'
 def connect():
  c=sqlite3.connect(db); c.row_factory=sqlite3.Row; return c
 monkeypatch.setattr(mod,'connect',connect); mod.init_v740()

def test_engineering_workflow_and_approval(monkeypatch,tmp_path):
 setup_db(monkeypatch,tmp_path)
 w=mod.create_workflow('RAXIAL revisão CAD','engineering','RAXIAL-01')
 assert len(w['steps'])==7
 assert mod.approve_step(w['id'],'sketch_plan')['approval_required']
 with pytest.raises(ValueError): mod.complete_step(w['id'],'sketch_plan','preview feito',True)
 assert mod.approve_step(w['id'],'sketch_plan',True)['approved']
 assert mod.complete_step(w['id'],'sketch_plan','Prévia revisada',True)['workflow_status']=='active'

def test_artifacts_report_and_completion(monkeypatch,tmp_path):
 setup_db(monkeypatch,tmp_path)
 w=mod.create_workflow('Pesquisa de materiais','research')
 mod.add_artifact(w['id'],'sources','Artigo A','Revisão bibliográfica','https://example.org')
 for step in w['steps']:
  if step['approval_required']: mod.approve_step(w['id'],step['step_key'],True)
  mod.complete_step(w['id'],step['step_key'],'Conferido',True)
 got=mod.get_workflow(w['id'])
 assert got['status']=='completed' and len(got['artifacts'])==1
 report=mod.report_markdown(w['id'])
 assert 'Artigo A' in report and 'não certifica' in report

def test_pause_resume_and_invalid(monkeypatch,tmp_path):
 setup_db(monkeypatch,tmp_path)
 w=mod.create_workflow('Teste')
 assert mod.pause_workflow(w['id'])['confirmation_required']
 assert mod.pause_workflow(w['id'],True)['paused']
 assert mod.resume_workflow(w['id'],True)['resumed']
 with pytest.raises(ValueError): mod.create_workflow('bad','unknown')
