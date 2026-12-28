import json
import pytest
import jarvis.database as db
from jarvis import orchestration
from jarvis import julia_runtime_v747 as runtime

def setup_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "runtime747.db"))
    db.init_db()
    runtime.init_v747()

def test_checkpoint_and_recover_requires_approval(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    task=orchestration.create_task("Integrar módulos Julia", "Teste de checkpoint")
    orchestration.approve_task(task["id"])
    cp=runtime.checkpoint_task(task["id"], {"phase":"android_sync","cursor":17}, "antes-da-integracao")
    latest=runtime.latest_checkpoint(task["id"])
    assert cp["sequence"] == 1
    assert latest["payload"]["payload"]["cursor"] == 17
    recovered=runtime.recover_interrupted_task(task["id"])
    assert recovered["status"] == "blocked"
    assert recovered["approval_required"] is True
    assert recovered["execution_resumed"] is False
    assert orchestration.get_task(task["id"])["status"] == "blocked"

def test_monitor_heartbeat_and_timeline(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    task=orchestration.create_task("Validar sincronização")
    orchestration.approve_task(task["id"])
    hb=runtime.heartbeat(task["id"],"android-pull")
    assert hb["event"] == "android-pull"
    report=runtime.monitor_tasks()
    found=next(x for x in report["tasks"] if x["id"]==task["id"])
    assert found["monitor_state"] == "active"
    assert any(x["event"]=="task_proposed" for x in runtime.task_timeline(task["id"]))

def test_recovery_rejects_missing_checkpoint_and_completed_task(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    task=orchestration.create_task("Tarefa sem checkpoint")
    with pytest.raises(ValueError,match="checkpoint"):
        runtime.recover_interrupted_task(task["id"])
    orchestration.approve_task(task["id"])
    orchestration.update_task_state(task["id"],"done")
    runtime.checkpoint_task(task["id"],{"ok":True})
    with pytest.raises(ValueError,match="concluídas"):
        runtime.recover_interrupted_task(task["id"])
