import pytest
import jarvis.database as db
from jarvis import orchestration


def setup_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "orchestration.db"))
    db.init_db()


def test_task_requires_approval_and_cannot_start_execution(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    task = orchestration.create_task("Auditar segurança do JARVIS", "Revisar dependências e configuração")
    assert task["status"] == "proposed"
    assert task["approval_required"] == 1
    assert task["suggested_agent"] == "security"
    approved = orchestration.approve_task(task["id"])
    assert approved["status"] == "approved"
    assert approved["approval_required"] == 0
    with pytest.raises(ValueError, match="não está habilitada"):
        orchestration.update_task_state(task["id"], "in_progress")


def test_messages_are_recorded_but_not_dispatched(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    task = orchestration.create_task("Pesquisa sobre neurociência")
    message = orchestration.add_message(task["id"], "researcher", "Prepare um mapa de literatura", "request")
    assert message["delivery"] == "not_dispatched"
    assert orchestration.list_messages(task["id"])[0]["body"] == "Prepare um mapa de literatura"


def test_unknown_agent_and_priority_are_rejected(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    with pytest.raises(ValueError):
        orchestration.create_task("Tarefa válida", priority="urgent")
    with pytest.raises(ValueError):
        orchestration.create_task("Tarefa válida", assigned_to="unknown")
