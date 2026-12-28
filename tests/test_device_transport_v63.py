import uuid
from jarvis import device_sync, device_transport


def test_push_enforces_entity_base_version_and_returns_operation_ids(tmp_path, monkeypatch):
    monkeypatch.setattr(device_sync, "DB", tmp_path / "devices.sqlite")
    monkeypatch.setattr(device_transport, "DB", tmp_path / "transport.sqlite")
    code = device_sync.create_pairing_code()["code"]
    paired = device_sync.redeem_pairing_code(code, "Android", "client-a")
    token = paired["session_token"]
    entity = str(uuid.uuid4())
    first_id, second_id = str(uuid.uuid4()), str(uuid.uuid4())
    first = {"op_id": first_id, "entity_type": "note", "entity_id": entity,
             "base_version": 0, "payload": {"text": "primeira versão"}}
    second = {"op_id": second_id, "entity_type": "note", "entity_id": entity,
              "base_version": 0, "payload": {"text": "edição concorrente"}}
    result1 = device_transport.push(token, [first])
    result2 = device_transport.push(token, [second])
    assert result1["accepted"] == 1 and result1["accepted_op_ids"] == [first_id]
    assert result2["conflicts"] == 1 and result2["conflict_op_ids"] == [second_id]


def test_push_duplicate_is_reported_separately(tmp_path, monkeypatch):
    monkeypatch.setattr(device_sync, "DB", tmp_path / "devices.sqlite")
    monkeypatch.setattr(device_transport, "DB", tmp_path / "transport.sqlite")
    code = device_sync.create_pairing_code()["code"]
    paired = device_sync.redeem_pairing_code(code, "Android", "client-b")
    operation = {"op_id": str(uuid.uuid4()), "entity_type": "task", "entity_id": "task-1",
                 "base_version": 0, "payload": {"title": "Teste"}}
    device_transport.push(paired["session_token"], [operation])
    again = device_transport.push(paired["session_token"], [operation])
    assert again["duplicates"] == 1
    assert again["duplicate_op_ids"] == [operation["op_id"]]


def test_sync_payload_rejects_camel_case_credentials():
    import pytest
    with pytest.raises(ValueError, match="Credenciais"):
        device_transport._safe_payload({"profile": {"apiKey": "not-for-sync"}})


def test_event_payload_is_encrypted_at_rest_and_decrypted_on_pull(tmp_path, monkeypatch):
    monkeypatch.setattr(device_sync, "DB", tmp_path / "devices.sqlite")
    monkeypatch.setattr(device_transport, "DB", tmp_path / "transport.sqlite")
    monkeypatch.setattr(device_transport, "KEY_FILE", tmp_path / "device_transport.key")
    code = device_sync.create_pairing_code()["code"]
    paired_a = device_sync.redeem_pairing_code(code, "Android A", "client-a")
    code_b = device_sync.create_pairing_code()["code"]
    paired_b = device_sync.redeem_pairing_code(code_b, "Android B", "client-b")
    op = {"op_id": str(uuid.uuid4()), "entity_type": "note", "entity_id": "secret-note",
          "base_version": 0, "payload": {"text": "conteúdo privado de teste"}}
    device_transport.push(paired_a["session_token"], [op])
    import sqlite3
    with sqlite3.connect(device_transport.DB) as db:
        stored = db.execute("SELECT payload FROM sync_events").fetchone()[0]
    assert "conteúdo privado de teste" not in stored
    assert device_transport.KEY_FILE.exists()
    received = device_transport.pull(paired_b["session_token"], 0, 10)
    assert received["events"][0]["payload"]["text"] == "conteúdo privado de teste"


def test_reusing_operation_id_with_changed_entity_metadata_is_conflict(tmp_path, monkeypatch):
    monkeypatch.setattr(device_sync, "DB", tmp_path / "devices.sqlite")
    monkeypatch.setattr(device_transport, "DB", tmp_path / "transport.sqlite")
    code = device_sync.create_pairing_code()["code"]
    paired = device_sync.redeem_pairing_code(code, "Android", "client")
    op_id = str(uuid.uuid4())
    one = {"op_id": op_id, "entity_type": "note", "entity_id": "one", "base_version": 0, "payload": {"text": "same"}}
    two = {"op_id": op_id, "entity_type": "note", "entity_id": "two", "base_version": 0, "payload": {"text": "same"}}
    device_transport.push(paired["session_token"], [one])
    result = device_transport.push(paired["session_token"], [two])
    assert result["conflicts"] == 1
