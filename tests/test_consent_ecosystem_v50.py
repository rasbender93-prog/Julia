import pytest
from jarvis import consent
from jarvis.repository_adapters import repository_status

def test_consent_requires_explicit_approval_and_never_executes(tmp_path, monkeypatch):
    monkeypatch.setattr(consent, "DB", tmp_path/"consents.sqlite3")
    req=consent.create_request("cloud_compute","start_gpu_job","Executar tarefa GPU de teste","job:test")
    assert req["status"]=="pending"
    with pytest.raises(PermissionError):
        consent.authorize_execution(req["id"],"cloud_compute")
    approved=consent.decide(req["id"],True,"Aprovado para teste")
    assert approved["status"]=="approved"
    check=consent.authorize_execution(req["id"],"cloud_compute")
    assert check["authorized"] is True
    assert check["execution"]=="not_performed"

def test_reject_and_prevent_redecision(tmp_path, monkeypatch):
    monkeypatch.setattr(consent, "DB", tmp_path/"consents.sqlite3")
    req=consent.create_request("publish_content","publish","Publicar vídeo de teste")
    consent.decide(req["id"],False,"Não autorizado")
    with pytest.raises(ValueError):
        consent.decide(req["id"],True)

def test_unknown_category_is_rejected():
    with pytest.raises(ValueError):
        consent.create_request("unknown","do","Do something")

def test_repository_registry_fails_closed():
    data=repository_status()
    assert len(data["repositories"])==14
    openjarvis = next(x for x in data["repositories"] if x["id"] == "openjarvis")
    assert openjarvis["status"] == "integrated_optional_adapter"
    assert not openjarvis["connected"] and not openjarvis["execution_enabled"]
    assert all(not x["connected"] and not x["execution_enabled"] for x in data["repositories"] if x["id"] != "openjarvis")
