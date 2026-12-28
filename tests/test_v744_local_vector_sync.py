import json, sqlite3
from jarvis import julia_workspace_v744 as v

def test_local_vector_is_deterministic_and_normalized():
    a=v.embed_local('JARVIS memória contextual documentos')
    b=v.embed_local('JARVIS memória contextual documentos')
    assert a==b and len(a)==384
    assert abs(sum(x*x for x in a)-1)<1e-5
    assert v.embed_local('')==[0.0]*384

def test_mobile_event_queue_idempotent_and_ack(monkeypatch):
    db=sqlite3.connect(':memory:'); db.row_factory=sqlite3.Row
    db.execute('CREATE TABLE julia_mobile_events_v744(event_id TEXT PRIMARY KEY,device_id TEXT,event_type TEXT,payload_json TEXT,created_at TEXT,acked INTEGER DEFAULT 0)')
    class Ctx:
        def __enter__(self): return db
        def __exit__(self,*a): db.commit()
    monkeypatch.setattr(v,'connect',lambda:Ctx())
    one=v.enqueue_mobile_event('android-1','workflow_result',{'ok':True},'evt-1')
    two=v.enqueue_mobile_event('android-1','workflow_result',{'ok':True},'evt-1')
    assert one['event_id']==two['event_id']
    pending=v.pull_mobile_events('android-1')
    assert pending['count']==1 and pending['events'][0]['payload']=={'ok':True}
    assert v.ack_mobile_events('android-1',['evt-1'])['acked']==1
    assert v.pull_mobile_events('android-1')['count']==0
