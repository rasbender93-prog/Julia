import sqlite3
from pathlib import Path
import pytest
from jarvis import database, backup_manager, compute_router, orchestration, agent_runtime


def test_backup_create_verify_and_restore(tmp_path, monkeypatch):
    dbfile=tmp_path/'jarvis.sqlite'
    monkeypatch.setattr(database,'DB_PATH',str(dbfile))
    monkeypatch.setattr(backup_manager,'DB_PATH',str(dbfile))
    monkeypatch.setattr(backup_manager,'BACKUP_DIR',tmp_path/'backups')
    database.init_db()
    database.save_message('user','versão inicial')
    first=backup_manager.create_backup('teste')
    assert first['verified'] is True
    database.save_message('user','mensagem posterior')
    with pytest.raises(PermissionError): backup_manager.restore_backup(first['id'],False)
    restored=backup_manager.restore_backup(first['id'],True)
    assert restored['verified'] is True
    rows=database.get_history()
    assert [x['content'] for x in rows]==['versão inicial']
    assert restored['safety_backup'] != first['id']


def test_backup_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(backup_manager,'BACKUP_DIR',tmp_path)
    with pytest.raises(ValueError): backup_manager.restore_backup('../jarvis.db',True)


def test_compute_router_respects_local_only():
    result=compute_router.recommend('3d_reconstruction','local_only',False,8,'low')
    assert result['recommendation']=='local'
    assert result['data_that_may_leave_device']=='nenhum'
    assert result['dispatch_performed'] is False


def test_compute_router_cloud_for_video_requires_approval():
    result=compute_router.recommend('video_generation','restricted',False,16,'normal')
    assert result['recommendation']=='media_provider'
    assert result['approval_required_before_external_use'] is True
    assert result['dispatch_performed'] is False


def test_agent_runtime_only_runs_approved_developer_or_reviewer(tmp_path, monkeypatch):
    monkeypatch.setattr(database,'DB_PATH',str(tmp_path/'runtime.db'))
    database.init_db()
    task=orchestration.create_task('Executar testes unitários',assigned_to='developer')
    with pytest.raises(ValueError): agent_runtime.run_project_tests(task['id'],True)
    orchestration.approve_task(task['id'])
    class Proc:
        returncode=0; stdout='8 passed'; stderr=''
    called={}
    def fake_run(args,**kwargs):
        called['args']=args; called['kwargs']=kwargs
        return Proc()
    monkeypatch.setattr(agent_runtime.subprocess,'run',fake_run)
    result=agent_runtime.run_project_tests(task['id'],True)
    assert result['status']=='passed'
    assert called['kwargs']['shell'] is False
    assert called['args'][1:]==['-m','pytest','-q','tests']
    assert orchestration.get_task(task['id'])['status']=='review'


def test_agent_runtime_requires_confirmation(tmp_path, monkeypatch):
    monkeypatch.setattr(database,'DB_PATH',str(tmp_path/'runtime2.db'))
    database.init_db()
    task=orchestration.create_task('Executar testes',assigned_to='developer')
    orchestration.approve_task(task['id'])
    with pytest.raises(PermissionError): agent_runtime.run_project_tests(task['id'],False)


def test_local_only_blocks_cloud_only_video():
    result=compute_router.recommend('video_generation','local_only',False,8,'low')
    assert result['recommendation']=='unavailable_under_local_only'
    assert result['approval_required_before_external_use'] is False
