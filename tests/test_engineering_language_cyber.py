import pytest
import jarvis.database as db
from jarvis import engineering, language_interface, orchestration
from jarvis.cyber_defense import learning_path, local_dependency_inventory


def setup_db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "new_modules.db"))
    db.init_db()


def test_cyber_learning_and_inventory_are_defensive():
    path = learning_path()
    assert path["mode"] == "defensive_education"
    assert len(path["sources"]) == 2
    assert "exploração de terceiros" in path["excluded_actions"]
    assert local_dependency_inventory()["scope"].startswith("Inventário declarativo")


def test_engineering_divider_is_bounded_and_educational(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    result = engineering.voltage_divider(5, 1000, 1000)
    assert result["output_voltage_v"] == 2.5
    assert result["mode"] == "ideal_simulation_only"
    with pytest.raises(ValueError):
        engineering.voltage_divider(120, 1000, 1000)


def test_cad_generator_bounds_and_source(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    result = engineering.enclosure_scad(60, 40, 25)
    assert result["format"] == "openscad"
    assert "difference()" in result["source"]
    assert result["physical_validation_required"] is True
    with pytest.raises(ValueError):
        engineering.enclosure_scad(500, 40, 25)
    with pytest.raises(ValueError):
        engineering.enclosure_scad(20, 20, 10, 2, 10)


def test_language_profile_is_user_controlled_and_versioned(tmp_path, monkeypatch):
    setup_db(tmp_path, monkeypatch)
    assert language_interface.get_preferences()["profile"] == "empathetic"
    saved = language_interface.set_profile("technical")
    assert saved["profile"] == "technical"
    assert "precisão técnica" in language_interface.system_instruction()


def test_specialist_routing_includes_mechanical_electrical_and_cad():
    assert orchestration.recommend_agent("Projeto de engenharia mecânica") == "mechanical"
    assert orchestration.recommend_agent("Simular circuito eletrônico") == "electrical"
    assert orchestration.recommend_agent("Criar modelo para impressão 3D") == "cad"
