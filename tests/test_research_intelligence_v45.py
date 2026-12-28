import pytest
from jarvis import config
from jarvis.academic_research.pipeline import create_project
from jarvis.academic_research.catalog import save_record
from jarvis.academic_research.importers import parse_ris, parse_bibtex, zotero_status
from jarvis.academic_research.systematic_review import create_protocol, record_screening

@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, 'DB_PATH', str(tmp_path/'test.db'))

def test_ris_import_parser():
    rows=parse_ris('TY  - JOUR\nTI  - Paper One\nAU  - Silva, Ana\nPY  - 2023\nDO  - 10.1234/abc\nER  - ')
    assert rows[0]['title']=='Paper One' and rows[0]['doi']=='10.1234/abc' and rows[0]['year']==2023

def test_bibtex_import_parser():
    rows=parse_bibtex('@article{x, title={Paper Two}, author={Ana Silva and João Souza}, year={2022}, doi={10.1234/def}}')
    assert rows[0]['title']=='Paper Two' and len(rows[0]['authors'])==2 and rows[0]['year']==2022

def test_review_protocol_screening_flow():
    project=create_project('Revisão teste','Qual a efetividade da intervenção X?')
    record=save_record({'title':'Estudo teste','doi':'10.1111/test','source':'manual'},project['id'])
    protocol=create_protocol(project['id'],'Protocolo teste','Qual a efetividade da intervenção X?', ['adultos'], ['duplicatas'], ['Crossref'])
    updated=record_screening(protocol['id'],record['id'],'include','Atende ao título e resumo',stage='title_abstract')
    assert updated['flow']['screened_title_abstract']==1
    assert updated['flow']['awaiting_decision']==0

def test_screening_requires_record_linked_to_project():
    project=create_project('Projeto teste','Pergunta de pesquisa suficientemente longa?')
    other=save_record({'title':'Não vinculado','doi':'10.1111/other','source':'manual'})
    protocol=create_protocol(project['id'],'Protocolo','Pergunta suficientemente longa?',[],[],[])
    with pytest.raises(ValueError): record_screening(protocol['id'],other['id'],'exclude','Fora do escopo')

def test_screening_rejects_invalid_decision():
    project=create_project('Projeto teste','Pergunta de pesquisa suficientemente longa?')
    rec=save_record({'title':'Estudo','doi':'10.1111/ok','source':'manual'},project['id'])
    protocol=create_protocol(project['id'],'Protocolo','Pergunta suficientemente longa?',[],[],[])
    with pytest.raises(ValueError): record_screening(protocol['id'],rec['id'],'approve','')

def test_zotero_status_does_not_require_credentials():
    assert zotero_status()['configured'] is False
