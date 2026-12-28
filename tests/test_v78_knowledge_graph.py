import pytest
from jarvis import database
from jarvis.academic_research import catalog
from jarvis import knowledge_graph_v78 as graph

@pytest.fixture
def db(tmp_path,monkeypatch):
    monkeypatch.setattr(database,'DB_PATH',str(tmp_path/'v78.db'))
    monkeypatch.setattr(catalog,'connect',database.connect)
    database.init_db(); catalog.ensure_tables(); graph.init_v78()

def test_add_nodes_edges_and_snapshot(db):
    a=graph.add_node('concept','EEG','Sinais eletroencefalográficos')
    b=graph.add_node('concept','P300')
    e=graph.add_edge(a['id'],b['id'],'related_to','Relação temática','manual_review')
    snap=graph.graph_snapshot()
    assert snap['counts']=={'nodes':2,'edges':1}
    assert e['provenance']=='manual_review'
    assert graph.graph_search('P30')[0]['id']==b['id']

def test_rejects_invalid_nodes_edges_and_self_loop(db):
    with pytest.raises(ValueError): graph.add_node('unknown','x')
    a=graph.add_node('concept','A')
    with pytest.raises(ValueError): graph.add_edge(a['id'],a['id'],'related_to')
    with pytest.raises(KeyError): graph.add_edge(a['id'],'missing','related_to')
    with pytest.raises(ValueError): graph.add_edge(a['id'],'missing','made_up')

def test_catalog_records_become_reference_nodes_without_invented_edges(db):
    rec=catalog.save_record({'title':'BCI overview','doi':'10.1000/test','source':'test'})
    snap=graph.graph_snapshot()
    assert any(n['node_type']=='reference' and n['label']==rec['id'] for n in snap['nodes'])
    assert snap['counts']['edges']==0
