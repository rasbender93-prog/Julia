import pytest
from jarvis import database
from jarvis.academic_research import catalog
from jarvis import research_intelligence_v76 as v76
from jarvis import research_synthesis_v77 as v77

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database,'DB_PATH',str(tmp_path/'v77.db'))
    monkeypatch.setattr(catalog,'connect',database.connect)
    database.init_db(); catalog.ensure_tables(); v76.init_v76(); v77.init_v77()

def test_builds_auditable_synthesis_from_catalog_only(db):
    a=catalog.save_record({'title':'Paper with abstract','doi':'10.1234/a','abstract':'A limited abstract','year':2025,'source':'test'})
    b=catalog.save_record({'title':'Paper without abstract','doi':'10.1234/b','source':'test'})
    v76.assess_record(a['id'], evidence_level='human_feasibility', status='reviewed', limitations='Small sample')
    item=v77.build_synthesis('Evidence overview','What does this literature report?',[a['id'],b['id']])
    assert item['status']=='draft'
    assert item['synthesis']['coverage']['total']==2
    assert item['synthesis']['coverage']['with_abstract']==1
    assert item['synthesis']['included_records'][0]['evidence_assessment']['status']=='reviewed'
    assert v77.get_synthesis(item['id'])['id']==item['id']

def test_rejects_missing_duplicate_and_oversized_selection(db):
    with pytest.raises(ValueError): v77.build_synthesis('x','question',['x','x'])
    with pytest.raises(KeyError): v77.build_synthesis('x','question',['missing'])
    with pytest.raises(ValueError): v77.build_synthesis('x','question',[])
