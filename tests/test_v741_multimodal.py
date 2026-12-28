import sqlite3, base64, pytest
from pathlib import Path
from jarvis import julia_multimodal_v741 as m

def setup(monkeypatch,tmp_path):
 db=tmp_path/'v741.sqlite'
 def connect():
  c=sqlite3.connect(db); c.row_factory=sqlite3.Row; return c
 monkeypatch.setattr(m,'connect',connect); monkeypatch.setattr(m,'ROOT',tmp_path); m.init_v741()

def test_notifications_and_ack(monkeypatch,tmp_path):
 setup(monkeypatch,tmp_path)
 n=m.queue_notification('Julia','Tarefa concluída')
 assert len(m.pending_notifications())==1
 assert m.acknowledge_notification(n['notification_id'])['acknowledged']
 assert m.pending_notifications()==[]

def test_android_intents_are_bounded():
 d=m.android_intent_catalog()
 assert {x['id'] for x in d['intents']}=={'open_url','share_text','open_file'}
 assert d['arbitrary_package_launch'] is False

def test_file_upload_validation_and_storage(monkeypatch,tmp_path):
 setup(monkeypatch,tmp_path)
 raw=b'hello jarvis'
 d=m.save_mobile_file('note.txt','text/plain',base64.b64encode(raw).decode())
 assert d['stored'] and d['size']==len(raw)
 assert (tmp_path/'data'/'mobile_shared'/f"{d['file_id']}_note.txt").read_bytes()==raw
 with pytest.raises(ValueError): m.save_mobile_file('../bad.exe','application/octet-stream',base64.b64encode(raw).decode())
 with pytest.raises(ValueError): m.save_mobile_file('big.txt','text/plain','')

def test_desktop_requires_allowlist_and_confirmation(monkeypatch,tmp_path):
 setup(monkeypatch,tmp_path)
 monkeypatch.setattr(m,'_allowed_apps',lambda:{})
 with pytest.raises(PermissionError): m.prepare_launch('notepad')

def test_capabilities_are_truthful():
 d=m.multimodal_capabilities()
 assert d['always_listening'] is False and d['server_audio_storage'] is False
 assert 'approximation' in d['lip_sync']
