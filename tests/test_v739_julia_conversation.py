import sqlite3
from jarvis import julia_conversation_v739 as mod


def setup_db(monkeypatch, tmp_path):
    db=tmp_path/'v739.sqlite'
    def connect():
        c=sqlite3.connect(db); c.row_factory=sqlite3.Row; return c
    monkeypatch.setattr(mod,'connect',connect)
    mod.init_v739()


def test_session_roundtrip_and_cross_device(monkeypatch,tmp_path):
    setup_db(monkeypatch,tmp_path)
    s=mod.create_session('Projeto CAD','Windows')
    mod.append_message(s['id'],'user','Analisar o sketch','Android')
    mod.append_message(s['id'],'assistant','Aguardando o relatório','Windows')
    got=mod.get_session(s['id'])
    assert got['messages'][0]['device']=='Android'
    assert got['messages'][1]['role']=='assistant'
    assert mod.list_sessions()[0]['id']==s['id']


def test_context_requires_confirmation(monkeypatch,tmp_path):
    setup_db(monkeypatch,tmp_path)
    s=mod.create_session()
    assert mod.save_context(s['id'],{'project':'RAXIAL'},False)['approval_required']
    assert mod.save_context(s['id'],{'project':'RAXIAL'},True)['saved']
    assert mod.get_session(s['id'])['context']['project']=='RAXIAL'


def test_validation_and_closed_session(monkeypatch,tmp_path):
    setup_db(monkeypatch,tmp_path)
    s=mod.create_session()
    try: mod.append_message('bad-id','user','x')
    except ValueError: pass
    else: raise AssertionError('invalid id accepted')
    assert mod.close_session(s['id'],True)['closed']
    try: mod.append_message(s['id'],'user','continuar')
    except ValueError: pass
    else: raise AssertionError('closed session accepted messages')
