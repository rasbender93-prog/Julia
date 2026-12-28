import sqlite3, hashlib
import pytest
from pathlib import Path
from jarvis import julia_workspace_v742 as v742, julia_workspace_v743 as m

def setup(monkeypatch,tmp_path):
    db=tmp_path/'v743.sqlite'
    def connect():
        c=sqlite3.connect(db); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
    monkeypatch.setattr(v742,'connect',connect); monkeypatch.setattr(m,'connect',connect)
    monkeypatch.setattr(v742,'audit',lambda *a,**k:None); monkeypatch.setattr(m,'audit',lambda *a,**k:None)
    v742.init_v742(); m.init_v743(); monkeypatch.setattr(m,'ROOT',tmp_path)

def test_semantic_index_and_search(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    folder=tmp_path/'workspace'; folder.mkdir(); p=folder/'spec.txt'; p.write_text('RAXIAL motor axial geometry six phase stator rotor parameters',encoding='utf-8')
    out=m.index_local_document(str(p),'task-1','workspace')
    assert out['chunks_indexed']==1
    found=m.search_memory('motor axial stator','task-1')
    assert found['results'] and found['results'][0]['title']=='spec.txt'

def test_private_reference_not_returned_in_search(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    folder=tmp_path/'workspace'; folder.mkdir(); p=folder/'private.txt'; p.write_text('secret research motor',encoding='utf-8')
    m.index_local_document(str(p),'','private')
    assert m.search_memory('secret research')['results']==[]

def test_index_rejects_outside_workspace(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    p=tmp_path/'outside.txt'; p.write_text('not allowed')
    with pytest.raises(PermissionError): m.index_local_document(str(p))

def test_orchestrator_plans_allowlisted_tools_and_resumes(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    w=v742.create_workflow('Engineering','CAD and report',['Inspecionar janela do FreeCAD','Indexar documento PDF','Preparar relatório'])
    plan=m.plan_tools_for_workflow(w['workflow']['id'])
    assert [x['tool_id'] for x in plan['plan']]==['inspect_desktop','index_document','prepare_report']
    assert m.run_status(plan['run_id'])['status']=='planned'
    assert m.update_run(plan['run_id'],'paused')['status']=='paused'
    assert m.update_run(plan['run_id'],'running')['status']=='running'

def test_linked_uia_binds_ticket_to_exact_workflow_step(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    w=v742.create_workflow('UIA','Testar botão',['Inspecionar botão'])
    step=w['steps'][0]
    monkeypatch.setattr(v742,'prepare_uia_invoke',lambda *a,**k:{'ticket_id':'ticket-1','status':'pending_confirmation'})
    ticket=m.prepare_linked_uia(w['workflow']['id'],step['id'],'Editor',123,'save','Button')
    assert ticket['step_id']==step['id']
    monkeypatch.setattr(v742,'confirm_uia_invoke',lambda *a,**k:{'executed':True,'method':'UIA InvokePattern'})
    result=m.confirm_linked_uia('ticket-1',True)
    assert result['executed'] is True
    assert v742.get_workflow(w['workflow']['id'])['steps'][0]['status']=='completed'

def test_android_result_receipt(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    x=m.record_android_result('device-1','workflow-1',{'status':'shared','file':'report.pdf'})
    assert x['stored'] is True

def test_office_xml_extraction(tmp_path):
    import zipfile
    p=tmp_path/'sample.docx'
    with zipfile.ZipFile(p,'w') as z: z.writestr('word/document.xml','<w:document xmlns:w="x"><w:t>Julia engineering report</w:t></w:document>')
    assert 'Julia engineering report' in m._extract(p)

def test_capabilities_do_not_claim_blender_validation():
    c=m.capabilities()
    assert 'no validated rigged GLB claimed' in c['julia_3d']

def test_interrupted_run_recovery_and_resume(monkeypatch,tmp_path):
    setup(monkeypatch,tmp_path)
    w=v742.create_workflow('Recover','Task',['Inspect'])
    plan=m.plan_tools_for_workflow(w['workflow']['id'])
    m.update_run(plan['run_id'],'running')
    recovered=m.recover_interrupted_runs()
    assert recovered['recovered']==1
    assert m.run_status(plan['run_id'])['status']=='paused'
    assert m.resume_run(plan['run_id'])['status']=='running'
