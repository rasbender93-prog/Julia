import pytest
from jarvis import database
from jarvis.research_evidence_v720 import (
 init_v720, status, create_project, add_evidence, add_claim,
 list_projects, list_evidence, list_claims, project_report
)

def setup_db(tmp_path,monkeypatch):
 monkeypatch.setattr(database,"DB_PATH",str(tmp_path/"test.sqlite3"))
 init_v720()
 return create_project({"title":"Projeto de genômica","question":"Quais evidências públicas descrevem biopolímeros microbianos?","research_area":"biopolymer_genomics","status":"planning"})

def test_status_has_no_automated_truth_claim():
 s=status()
 assert s["claim_traceability"] is True
 assert s["automated_truth_assessment"] is False

def test_project_and_evidence_persist(tmp_path,monkeypatch):
 p=setup_db(tmp_path,monkeypatch)
 e=add_evidence({"project_id":p["id"],"item_type":"publication","title":"Review on biopolymers","source_url":"https://example.org/review","identifier":"doi:10.x/example","evidence_level":"systematic_review","summary":"A review describing published research.","limitations":"Scope may be limited."})
 assert list_projects()[0]["id"]==p["id"]
 assert list_evidence(p["id"])[0]["id"]==e["id"]

def test_claim_links_only_same_project_sources(tmp_path,monkeypatch):
 p=setup_db(tmp_path,monkeypatch)
 e=add_evidence({"project_id":p["id"],"item_type":"dataset","title":"Public dataset record","source_url":"https://example.org/dataset","evidence_level":"database_metadata","summary":"Metadata record only."})
 c=add_claim({"project_id":p["id"],"claim":"The dataset contains transcriptomic metadata.","evidence_item_ids":[e["id"]],"confidence":"low","rationale":"Only the catalogue record was reviewed."})
 assert list_claims(p["id"])[0]["evidence_item_ids"]==[e["id"]]
 assert project_report(p["id"])["summary"]["claims"]==1

def test_cross_project_link_rejected(tmp_path,monkeypatch):
 p1=setup_db(tmp_path,monkeypatch)
 p2=create_project({"title":"Outro projeto","question":"Que metadados estão disponíveis para comparação?","research_area":"genomics"})
 e=add_evidence({"project_id":p1["id"],"item_type":"publication","title":"Source one","source_url":"https://example.org/one","evidence_level":"preprint","summary":"Short source summary."})
 with pytest.raises(ValueError):
  add_claim({"project_id":p2["id"],"claim":"A claim that cites another project source.","evidence_item_ids":[e["id"]],"confidence":"not_assessed","rationale":"Cross-project references are not accepted."})

def test_bad_url_or_level_rejected(tmp_path,monkeypatch):
 p=setup_db(tmp_path,monkeypatch)
 base={"project_id":p["id"],"item_type":"publication","title":"Bad source","source_url":"http://example.org","evidence_level":"made_up","summary":"Short source summary."}
 with pytest.raises(ValueError): add_evidence(base)

def test_report_flags_unlinked_claims(tmp_path,monkeypatch):
 p=setup_db(tmp_path,monkeypatch)
 add_claim({"project_id":p["id"],"claim":"A claim awaiting source review.","evidence_item_ids":[],"confidence":"not_assessed","rationale":"This is pending literature verification."})
 r=project_report(p["id"])
 assert r["summary"]["claims_without_linked_sources"]==1

def test_unknown_project_report_rejected(tmp_path,monkeypatch):
 monkeypatch.setattr(database,"DB_PATH",str(tmp_path/"test.sqlite3"))
 init_v720()
 with pytest.raises(ValueError): project_report("unknown")
