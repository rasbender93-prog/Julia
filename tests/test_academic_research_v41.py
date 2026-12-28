import os
import pytest
from jarvis.academic_research.ars_connector import discover_ars
from jarvis.academic_research.pipeline import (
    create_project, get_project, record_checkpoint, ensure_tables
)

def test_ars_connector_reports_external_not_executed():
    result = discover_ars("/path/that/does/not/exist")
    assert result["integration_mode"] == "external_read_only_metadata"
    assert result["execution_enabled"] is False
    assert result["license"] == "CC BY-NC 4.0"

def test_ars_connector_discovers_skill_metadata(tmp_path):
    skill = tmp_path / "deep-research"
    skill.mkdir()
    (skill / "SKILL.md").write_text(
        '---\nname: deep-research\nversion: "2.12.1"\ndescription: Literature research\n---\n',
        encoding="utf-8"
    )
    result = discover_ars(str(tmp_path))
    assert result["installation_detected"] is True
    assert result["skills"]["deep-research"]["available"] is True
    assert result["skills"]["deep-research"]["version"] == "2.12.1"

def test_pipeline_creates_auditable_project():
    project = create_project("Estudo de exemplo", "Qual é a pergunta de pesquisa deste estudo?")
    fetched = get_project(project["id"])
    assert fetched["current_stage"] == "research"
    assert fetched["events"][0]["event_type"] == "project_created"

def test_integrity_gate_cannot_be_bypassed():
    project = create_project("Estudo de integridade", "Qual é a pergunta de pesquisa?")
    # Avança de forma demonstrativa até o primeiro gate.
    for _ in range(2):
        project = record_checkpoint(project["id"], "confirm")
    assert project["current_stage"] == "integrity_pre_review"
    with pytest.raises(PermissionError):
        record_checkpoint(project["id"], "confirm", integrity_verdict="unknown")

def test_integrity_gate_accepts_explicit_pass():
    project = create_project("Estudo aprovado", "Qual é a pergunta de pesquisa?")
    project = record_checkpoint(project["id"], "confirm")
    project = record_checkpoint(project["id"], "confirm")
    assert project["current_stage"] == "integrity_pre_review"
    project = record_checkpoint(project["id"], "confirm", integrity_verdict="pass")
    assert project["current_stage"] == "review"
