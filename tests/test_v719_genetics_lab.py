import pytest
from jarvis import database
from jarvis.genetics_lab_v719 import status, framework, training, init_v719, save_project, list_projects

def test_status_is_virtual_only():
    s=status()
    assert s["mode"]=="virtual_and_computational_only"
    assert s["wet_lab_protocols"] is False
    assert s["gene_editing_design"] is False
    assert s["physical_lab_design"] is False

def test_framework_has_governance_and_data_stewardship():
    f=framework()
    ids={x["id"] for x in f["workstreams"]}
    assert {"research_design","data_stewardship","ethics_oversight","quality_management"} <= ids
    assert f["physical_lab_boundary"]

def test_training_path_is_ordered():
    t=training()
    assert t["recommended_sequence"]==["fundamentals","data","omics","governance"]

def test_project_save_and_list(tmp_path,monkeypatch):
    monkeypatch.setattr(database,"DB_PATH",str(tmp_path/"test.sqlite3"))
    init_v719()
    p=save_project({"title":"Comparação de dados de celulose","objective":"Comparar metadados públicos de estudos genômicos sobre biopolímeros.","research_area":"biopolymer_genomics","data_scope":"public_only","oversight_status":"not_reviewed","notes":"Somente análise documental."})
    assert p["id"] and list_projects()[0]["title"]==p["title"]

def test_invalid_research_area_rejected():
    with pytest.raises(ValueError):
        save_project({"title":"Projeto inválido","objective":"Objetivo com extensão suficiente para validação.","research_area":"gene_editing","data_scope":"public_only","oversight_status":"not_reviewed"})

def test_invalid_scope_rejected():
    with pytest.raises(ValueError):
        save_project({"title":"Projeto inválido","objective":"Objetivo com extensão suficiente para validação.","research_area":"genomics","data_scope":"wet_lab","oversight_status":"not_reviewed"})
