import sqlite3
import pytest
from jarvis import backup_manager as bm


def test_backup_verify_is_read_only_and_detects_tamper(tmp_path, monkeypatch):
    db = tmp_path / 'jarvis.sqlite'
    c = sqlite3.connect(db)
    c.execute('CREATE TABLE sample(value TEXT)')
    c.execute("INSERT INTO sample VALUES('preserve')")
    c.commit(); c.close()
    monkeypatch.setattr(bm, 'DB_PATH', str(db))
    monkeypatch.setattr(bm, 'BACKUP_DIR', tmp_path / 'backups')
    created = bm.create_backup('test')
    before = db.read_bytes()
    result = bm.verify_backup(created['id'])
    assert result['verified'] is True
    assert db.read_bytes() == before
    archive = bm.BACKUP_DIR / created['id']
    import zipfile
    with zipfile.ZipFile(archive) as z:
        original = {name: z.read(name) for name in z.namelist()}
    original['database.sqlite'] += b'tamper'
    with zipfile.ZipFile(archive, 'w') as z:
        for name, data in original.items():
            z.writestr(name, data)
    assert bm.verify_backup(created['id'])['verified'] is False
    assert db.read_bytes() == before


def test_backup_verify_rejects_path_traversal(tmp_path, monkeypatch):
    monkeypatch.setattr(bm, 'BACKUP_DIR', tmp_path)
    with pytest.raises(ValueError):
        bm.verify_backup('../outside.zip')
