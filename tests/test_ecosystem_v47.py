import pytest
from jarvis.learning_studio import create_study_plan, build_skill_outline
from jarvis.unified.ecosystem import ecosystem_status

def test_study_plan_is_structured_and_validated():
    plan=create_study_plan("Fisiologia","Compreender a regulação cardiovascular")
    assert len(plan["sequence"])==5
    assert "evidence_policy" in plan
    with pytest.raises(ValueError): create_study_plan("x","y")

def test_skill_outline_does_not_embed_source_text():
    result=build_skill_outline("Manual de estudo",["Explicar conceitos"],["homeostase"],["Comparar"],["Generalizar sem dados"])
    assert result["source_attestation_required"] is True
    assert result["chapters_loaded_on_demand"] is True
    assert "capítulos" in result["copyright_policy"]

def test_ecosystem_is_discovery_only(monkeypatch):
    monkeypatch.delenv("JARVIS_N8N_BASE_URL",raising=False)
    status=ecosystem_status()
    assert status["automation"]["n8n"]["execution_enabled"] is False
    assert status["media"]["yt_dlp"]["download_enabled"] is False
    assert status["security"]["strix"]["active_testing_enabled"] is False
    assert status["hardware"]["gpu_unlock"]["mode"]=="not_integrated"
