import pytest
from jarvis import device_sync as ds

@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ds, 'DB', tmp_path / 'sync.sqlite')
    return ds

def test_pairing_code_single_use_and_revocation(isolated):
    code = isolated.create_pairing_code()['code']
    paired = isolated.redeem_pairing_code(code, 'Android')
    assert isolated.authenticate_device(paired['session_token'])['name'] == 'Android'
    assert isolated.revoke_device(paired['device_id']) is True
    assert isolated.authenticate_device(paired['session_token']) is None
    with pytest.raises(ValueError): isolated.redeem_pairing_code(code, 'Second device')

def test_pairing_code_is_not_stored_in_plaintext(isolated):
    code = isolated.create_pairing_code()['code']
    import sqlite3
    with sqlite3.connect(isolated.DB) as c:
        stored = c.execute('select code_hash from pairing_codes').fetchone()[0]
    assert stored != code and len(stored) == 64

def test_encrypted_bundle_roundtrip_and_tamper_detection(isolated):
    source = {'format':'jarvis-sync-v1','operations':[]}
    encrypted = isolated.encrypt_bundle(source, 'uma frase segura de teste')
    assert encrypted['cipher'] == 'AES-256-GCM'
    assert isolated.decrypt_bundle(encrypted, 'uma frase segura de teste') == source
    encrypted['ciphertext'] = encrypted['ciphertext'][:-2] + 'AA'
    with pytest.raises(ValueError): isolated.decrypt_bundle(encrypted, 'uma frase segura de teste')

def test_short_passphrase_rejected(isolated):
    with pytest.raises(ValueError): isolated.encrypt_bundle({}, 'curta')

def test_conflict_requires_human_review(isolated):
    conflict = isolated.create_conflict('note','n-1',2,3,'Versões divergentes')
    assert isolated.list_conflicts()[0]['status'] == 'open'
    with pytest.raises(ValueError): isolated.resolve_conflict(conflict['conflict_id'], 'apply_remote')
    result = isolated.resolve_conflict(conflict['conflict_id'], 'keep_local')
    assert result['status'] == 'resolved'
    assert 'foi aplicado' in result['note']

def test_pairing_attempts_are_rate_limited(isolated):
    code = isolated.create_pairing_code()['code']
    for _ in range(10):
        with pytest.raises(ValueError): isolated.redeem_pairing_code('00000000', 'Unknown', 'test-client')
    with pytest.raises(ValueError, match='Muitas tentativas'):
        isolated.redeem_pairing_code(code, 'Android', 'test-client')

def test_incremental_device_transport_auth_idempotency_and_pull(isolated, tmp_path, monkeypatch):
    from jarvis import device_transport as dt
    monkeypatch.setattr(dt, 'DB', tmp_path / 'transport.sqlite')
    code = isolated.create_pairing_code()['code']
    paired = isolated.redeem_pairing_code(code, 'Tablet')
    op = {'op_id': '9a4c0f8e-4d3b-4d3f-9a6f-3c2e8b0f1a55', 'entity_type':'note',
          'entity_id':'note-1','base_version':0,'payload':{'text':'nota de teste'}}
    first = dt.push(paired['session_token'], [op])
    assert first['accepted'] == 1
    again = dt.push(paired['session_token'], [op])
    assert again['duplicates'] == 1
    # Another device receives the event but the origin does not echo it.
    code2 = isolated.create_pairing_code()['code']
    second = isolated.redeem_pairing_code(code2, 'Android')
    pulled = dt.pull(second['session_token'])
    assert pulled['events'][0]['entity_id'] == 'note-1'
    assert dt.pull(paired['session_token'])['events'] == []
    isolated.revoke_device(second['device_id'])
    with pytest.raises(PermissionError): dt.pull(second['session_token'])

def test_incremental_transport_rejects_nested_credentials(isolated, tmp_path, monkeypatch):
    from jarvis import device_transport as dt
    monkeypatch.setattr(dt, 'DB', tmp_path / 'transport.sqlite')
    code = isolated.create_pairing_code()['code']
    paired = isolated.redeem_pairing_code(code, 'Android')
    op = {'op_id': '9a4c0f8e-4d3b-4d3f-9a6f-3c2e8b0f1a55', 'entity_type':'note',
          'entity_id':'note-1','payload':{'metadata':{'api_key':'nope'}}}
    with pytest.raises(ValueError, match='Credenciais'):
        dt.push(paired['session_token'], [op])
