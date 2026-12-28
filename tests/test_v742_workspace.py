import sqlite3, hashlib, pytest
from jarvis import julia_workspace_v742 as m

def setup(monkeypatch,tmp_path):
    db=tmp_path/'v742.sqlite'
    def connect():
        c=sqlite3.connect(db); c.row_factory=sqlite3.Row; return c
    monkeypatch.setattr(m,'connect',connect)
    monkeypatch.setattr(m,'audit',lambda *a,**k: None)
    m.init_v742()

def test_memory_reference_scopes_and_hash(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    digest=hashlib.sha256(b'file').hexdigest()
    x=m.add_memory_reference('document','Especificação','library://spec.pdf',digest,'task-1','private')
    assert x['permission_scope']=='private'
    assert len(m.list_memory_references('task-1','owner'))==1
    assert m.list_memory_references('task-1','paired_device')==[]
    with pytest.raises(ValueError): m.add_memory_reference('document','x','uri','bad')

def test_workflow_checkpoint_and_report(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    w=m.create_workflow('Projeto CAD','Revisar geometria',['Inspecionar árvore','Preparar sketch','Validar firmware'])
    wid=w['workflow']['id']; first=w['steps'][0]
    updated=m.checkpoint(wid,first['id'],'completed','Árvore revisada','cad://inspection/1')
    assert updated['steps'][0]['status']=='completed'
    report=m.workflow_report(wid)
    assert 'Revisar geometria' in report and 'cad://inspection/1' in report

def test_workflow_rejects_invalid_status(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    w=m.create_workflow('A','B',['C'])
    with pytest.raises(ValueError): m.checkpoint(w['workflow']['id'],w['steps'][0]['id'],'run_anything')

def test_uia_only_allows_safe_control_types(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    monkeypatch.setattr(m,'inspect_controls',lambda *a,**k:{'controls':[{'automation_id':'save','control_type':'Button','enabled':True,'offscreen':False}]})
    monkeypatch.setattr(m.platform,'system',lambda:'Windows')
    with pytest.raises(ValueError): m.prepare_uia_invoke('Editor',123,'save','Edit')
    ticket=m.prepare_uia_invoke('Editor',123,'save','Button')
    assert ticket['status']=='pending_confirmation' and ticket['will_execute'] is False

def test_confirmation_is_required(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    assert m.confirm_uia_invoke('missing',False)['confirmation_required'] is True

def test_capabilities_are_truthful():
    d=m.capabilities()
    assert 'confirmed' in d['windows_uia'] and 'not_yet_render_validated' in d['julia_3d']
