import pytest
from jarvis.multiomics_v718 import status, sources, query_links, save_record, list_records
from jarvis import database

def test_status_is_metadata_only():
    s=status()
    assert s["live_api_fetch"] is False
    assert s["sequence_download"] is False
    assert s["source_count"] >= 6

def test_sources_have_provenance_fields():
    rows=sources()["sources"]
    assert all(x["url"].startswith("https://") and x["citation"] for x in rows)

def test_query_links_are_encoded_and_scoped():
    d=query_links("bacterial cellulose & transcriptome","all")
    assert d["results_fetched"] is False
    assert any("ncbi.nlm.nih.gov" in x["url"] for x in d["links"])
    assert "%26" in d["links"][0]["url"] or "bacterial+cellulose" in d["links"][0]["url"]

def test_domain_filter():
    d=query_links("PHA","proteome")
    assert all(x["kind"]=="proteome" for x in d["links"])

def test_invalid_query_or_domain():
    with pytest.raises(ValueError): query_links("x")
    with pytest.raises(ValueError): query_links("PHA","unknown")

def test_records_persist_metadata_only(tmp_path,monkeypatch):
    monkeypatch.setattr(database,"DB_PATH",str(tmp_path/"test.sqlite3"))
    from jarvis.multiomics_v718 import init_v718
    init_v718()
    r=save_record({"source_id":"ncbi_geo","accession":"GSE000000","organism":"example organism","omics_type":"transcriptome","biopolymer_topic":"cellulose","assay_or_record_type":"RNA-seq metadata","publication_doi":"N/A","evidence_level":"database_metadata","source_url":"https://www.ncbi.nlm.nih.gov/geo/","notes":"Metadata only."})
    assert r["created"] and list_records()[0]["accession"]=="GSE000000"

def test_invalid_record_rejected():
    with pytest.raises(ValueError): save_record({"source_id":"unknown"})
    with pytest.raises(ValueError): save_record({"source_id":"ncbi_geo","accession":"x","organism":"x","omics_type":"transcriptome","biopolymer_topic":"x","assay_or_record_type":"x","publication_doi":"x","evidence_level":"x","source_url":"file:///etc/passwd","notes":"x"})
