import uuid
import pytest
from jarvis import offline_sync as sync

@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(sync, "DB", tmp_path / "sync.sqlite")
    monkeypatch.setattr(sync, "DEVICE_FILE", tmp_path / "device_id")
    return sync

def test_local_queue_and_export_are_manual_only(isolated):
    item = isolated.enqueue("note", "note-1", {"text": "rascunho"})
    assert item["status"] == "pending"
    state = isolated.status()
    assert state["pending"] == 1
    assert state["network_sync_enabled"] is False
    bundle = isolated.export_bundle()
    assert bundle["format"] == "jarvis-sync-v1"
    assert len(bundle["operations"]) == 1

def test_import_is_idempotent_and_does_not_apply(isolated):
    other = isolated.enqueue("task", "task-1", {"title": "Estudar"})
    bundle = isolated.export_bundle()
    result = isolated.import_bundle(bundle)
    assert result["accepted"] == 0
    assert result["duplicates"] == 1
    assert "não aplica" in result["note"]

def test_imports_operation_from_another_device(isolated):
    op = {"op_id": str(uuid.uuid4()), "device_id": str(uuid.uuid4()),
          "entity_type": "preference", "entity_id": "theme", "base_version": 0,
          "payload": {"value": "dark"}, "created_at": "2026-01-01T00:00:00Z"}
    result = isolated.import_bundle({"format": "jarvis-sync-v1", "operations": [op]})
    assert result["accepted"] == 1
    assert isolated.status()["pending"] == 1

def test_rejects_secrets_and_unknown_types(isolated):
    with pytest.raises(ValueError): isolated.enqueue("note", "x", {"api_key": "no"})
    with pytest.raises(ValueError): isolated.enqueue("shell", "x", {"cmd": "no"})

def test_rejects_oversized_payload(isolated):
    with pytest.raises(ValueError): isolated.enqueue("note", "x", {"text": "a" * 70000})
