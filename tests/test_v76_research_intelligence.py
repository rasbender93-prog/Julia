import pytest
from jarvis import database
from jarvis.academic_research import catalog
from jarvis import research_intelligence_v76 as v76

@pytest.fixture
def db(tmp_path, monkeypatch):
    path=str(tmp_path/'v76.db')
    monkeypatch.setattr(database,'DB_PATH',path)
    monkeypatch.setattr(catalog,'connect',database.connect)
    database.init_db(); catalog.ensure_tables(); v76.init_v76()
    return path

def test_evidence_assessment_is_manual_and_persistent(db):
    rec=catalog.save_record({'title':'Synthetic BCI evidence review','doi':'10.1234/example.2026','authors':[],'year':2026,'source':'test'})
    item=v76.assess_record(rec['id'],evidence_level='review',population='Literature review',sample_size='12 papers',limitations='Heterogeneous methods',status='reviewed')
    assert item['status']=='reviewed'
    assert v76.list_assessments('reviewed')[0]['record_id']==rec['id']
    changed=v76.assess_record(rec['id'],evidence_level='systematic_review',status='to_review')
    assert changed['id']==item['id']
    assert len(v76.list_assessments())==1

def test_evidence_rejects_unknown_records_and_invalid_grades(db):
    with pytest.raises(KeyError): v76.assess_record('missing')
    with pytest.raises(ValueError): v76.assess_record('x',evidence_level='high_quality')

def test_research_questions_and_dashboard(db):
    q=v76.create_question('Feedback multimodal','Quais métricas avaliam feedback audiovisual?','multimodal')
    assert v76.list_questions()[0]['id']==q['id']
    dash=v76.dashboard_v76()
    assert dash['version']=='7.6.0'
    assert dash['open_research_questions']==1
    assert 'manual' in dash['methodology_note']
