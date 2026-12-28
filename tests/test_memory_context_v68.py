import pytest
from jarvis import memory_context as m

@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    db=tmp_path/'memory.db'
    monkeypatch.setattr(m,'DB_PATH',str(db))
    m.init_memory()

def test_proposal_requires_approval_before_search():
    item=m.propose_memory('project','Projeto JARVIS','Integração de memória local')
    assert item['approved'] is False
    assert m.search_memory('memória local') == []
    assert m.approve_memory(item['id']) == {'id':item['id'],'approved':True}
    assert m.search_memory('memória local')[0]['id'] == item['id']

def test_scope_filter_and_delete():
    a=m.propose_memory('preference','Idioma','Português brasileiro')
    b=m.propose_memory('project','Projeto','Português no JARVIS')
    m.approve_memory(a['id']); m.approve_memory(b['id'])
    assert len(m.search_memory('Português',scope='project')) == 1
    assert m.delete_memory(a['id']) is True
    assert m.delete_memory(a['id']) is False

def test_reject_invalid_scope_and_empty_content():
    with pytest.raises(ValueError): m.propose_memory('session','x','y')
    with pytest.raises(ValueError): m.propose_memory('project',' ','texto')
