import json, sqlite3
from jarvis import julia_workspace_v745 as v

def test_hash_fallback_normalized_and_offline(monkeypatch):
    monkeypatch.delenv('JARVIS_EMBEDDING_MODEL_PATH',raising=False)
    model,vec=v._encode('memória semântica contextual')
    assert model=='hash-ngram-384' and len(vec)==384
    assert abs(sum(x*x for x in vec)-1)<1e-5

def test_encoder_fallback_is_explicit(monkeypatch):
    monkeypatch.setenv('JARVIS_EMBEDDING_MODEL_PATH','/nao-existe/modelo-local')
    model,vec=v._encode('teste')
    assert model.startswith('hash-ngram-384-fallback:') and len(vec)==384

def test_supervised_execution_requires_one_time_approval(monkeypatch):
    db=sqlite3.connect(':memory:'); db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE julia_step_executions_v745(run_id TEXT,step_id TEXT,status TEXT,approval_id TEXT,result_json TEXT,error TEXT,updated_at TEXT,PRIMARY KEY(run_id,step_id))')
    class Ctx:
        def __enter__(self): return db
        def __exit__(self,*a): db.commit()
    monkeypatch.setattr(v,'connect',lambda:Ctx())
    monkeypatch.setattr(v.v743,'run_status',lambda rid:{'plan':[{'step_id':'s1','tool_id':'prepare_report'}],'workflow_id':'w1','status':'planned'})
    monkeypatch.setattr(v.v742,'workflow_report',lambda wid:'# Relatório')
    monkeypatch.setattr(v.v743,'update_run',lambda *a,**k:{})
    monkeypatch.setattr(v,'audit',lambda *a,**k:None)
    prepared=v.prepare_step('r1','s1')
    denied=v.execute_step('r1','s1',prepared['approval_id'],False)
    assert denied['executed'] is False
    done=v.execute_step('r1','s1',prepared['approval_id'],True)
    assert done['verified'] is True and done['status']=='completed'
    try: v.execute_step('r1','s1',prepared['approval_id'],True)
    except ValueError: pass
    else: raise AssertionError('approval must be single use')


def test_resume_rotates_single_use_approval(monkeypatch):
    db=sqlite3.connect(':memory:'); db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE julia_step_executions_v745(run_id TEXT,step_id TEXT,status TEXT,approval_id TEXT,result_json TEXT,error TEXT,updated_at TEXT,PRIMARY KEY(run_id,step_id))')
    db.execute("INSERT INTO julia_step_executions_v745 VALUES('r1','s1','failed','old-ticket','{}','boom','now')")
    class Ctx:
        def __enter__(self): return db
        def __exit__(self,*a): db.commit()
    monkeypatch.setattr(v,'connect',lambda:Ctx())
    monkeypatch.setattr(v.v743,'update_run',lambda *a,**k:{})
    resumed=v.resume_step('r1','s1')
    assert resumed['requires_new_approval'] is True
    assert resumed['approval_id'] != 'old-ticket'
    row=db.execute("SELECT status,approval_id FROM julia_step_executions_v745 WHERE run_id='r1' AND step_id='s1'").fetchone()
    assert row['status']=='awaiting_approval'
    assert row['approval_id']==resumed['approval_id']
