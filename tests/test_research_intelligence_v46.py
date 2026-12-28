import pytest
from jarvis import config
from jarvis.academic_research.pipeline import create_project
from jarvis.academic_research.catalog import save_record
from jarvis.academic_research.systematic_review import create_protocol, cast_independent_vote, adjudicate
from jarvis.academic_research.evidence import save_extraction, list_extractions

@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", str(tmp_path/"v46.db"))

def setup_review():
    project=create_project("Projeto 4.6","Qual a efetividade da intervenção estudada?")
    record=save_record({"title":"Ensaio clínico de exemplo","doi":"10.5555/example","source":"manual"},project["id"])
    protocol=create_protocol(project["id"],"Revisão 4.6","Qual a efetividade da intervenção estudada?",["adultos"],["editoriais"],["PubMed"])
    return protocol,record

def test_dual_screening_requires_two_distinct_reviewers():
    p,r=setup_review()
    one=cast_independent_vote(p["id"],r["id"],"title_abstract","reviewer-a","include","Elegível")
    assert one["status"]=="awaiting_second_reviewer"
    again=cast_independent_vote(p["id"],r["id"],"title_abstract","reviewer-a","exclude","Revisão")
    assert again["reviewers_count"]==1
    with pytest.raises(ValueError):
        adjudicate(p["id"],r["id"],"title_abstract","include","Decisão final","coord")


def test_adjudication_records_final_decision():
    p,r=setup_review()
    cast_independent_vote(p["id"],r["id"],"title_abstract","reviewer-a","include","Sim")
    cast_independent_vote(p["id"],r["id"],"title_abstract","reviewer-b","exclude","Não")
    result=adjudicate(p["id"],r["id"],"title_abstract","maybe","Solicitar texto integral","adjudicator")
    assert result["status"]=="adjudicated"
    assert result["adjudication"]["decision"]=="maybe"

def test_evidence_extraction_requires_source_locator():
    p,r=setup_review()
    with pytest.raises(ValueError):
        save_extraction(p["id"],r["id"],"extractor",{"sample_size":"120"},"")
    saved=save_extraction(p["id"],r["id"],"extractor",{"sample_size":"120","study_design":"RCT"},"p. 4, tabela 1","moderate")
    assert saved["fields"]["sample_size"]=="120"
    assert len(list_extractions(p["id"]))==1

def test_fastapi_lifespan_replaces_deprecated_events():
    from jarvis.main import app
    assert app.router.lifespan_context is not None
    assert not any(getattr(route,"path",None)=="/startup" for route in app.routes)
