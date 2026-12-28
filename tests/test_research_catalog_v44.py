import pytest
from jarvis.academic_research import catalog
from jarvis.academic_research.catalog import normalize_doi, save_record, list_records, export_records, _openalex_abstract


def test_doi_normalization():
    assert normalize_doi("https://doi.org/10.1000/ABC.123") == "10.1000/abc.123"
    assert normalize_doi("not-a-doi") is None


def test_catalog_deduplicates_by_doi():
    a = save_record({"doi":"10.5555/TEST.1", "title":"Título A", "source":"crossref"})
    b = save_record({"doi":"https://doi.org/10.5555/test.1", "title":"Título A revisado", "source":"openalex"})
    assert a["id"] == b["id"]
    assert len([r for r in list_records() if r["doi"] == "10.5555/test.1"]) == 1


def test_catalog_rejects_empty_title():
    with pytest.raises(ValueError):
        save_record({"title":"   "})


def test_search_uses_both_public_providers_and_deduplicates(monkeypatch):
    class Response:
        def __init__(self, payload): self.payload = payload
        def raise_for_status(self): pass
        def json(self): return self.payload
    def fake_get(url, **kwargs):
        if "crossref" in url:
            return Response({"message":{"items":[{"DOI":"10.7777/ABC","title":["Same paper"],"author":[],"published":{"date-parts":[[2022]]}}]}})
        return Response({"results":[{"doi":"https://doi.org/10.7777/abc","title":"Same paper","authorships":[],"publication_year":2022}]})
    monkeypatch.setattr(catalog.requests, "get", fake_get)
    result = catalog.search_literature("test query", provider="both", rows=5)
    assert result["count"] == 1
    assert result["records"][0]["provenance"]["provider"] in {"crossref", "openalex"}


def test_search_rejects_short_query():
    with pytest.raises(ValueError):
        catalog.search_literature("ab")


def test_openalex_abstract_reconstruction():
    assert _openalex_abstract({"world":[1],"hello":[0]}) == "hello world"

def test_ris_and_bibtex_export():
    save_record({"doi":"10.8888/EXPORT","title":"Export test","authors":[{"given":"Ana","family":"Silva"}],"year":2024,"source":"manual"})
    assert "TY  - JOUR" in export_records("ris")
    assert "@article{" in export_records("bibtex")
