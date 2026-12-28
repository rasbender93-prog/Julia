import pytest
from jarvis import research_workspace_v75 as ws

@pytest.fixture
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(ws, 'DB_PATH', str(tmp_path / 'workspace.db'))
    ws.init_workspace()
    return tmp_path / 'workspace.db'

def test_workspace_persists_notes_and_decisions(isolated_db):
    note=ws.save_note('neuroscience','Revisão inicial','Resumo de evidência sintética.','https://example.org/paper')
    decision=ws.save_decision('bci','Escopo do laboratório','Manter simulação sintética.','Evitar conexão a hardware.')
    assert ws.list_notes()[0]['id']==note['id']
    assert ws.list_decisions()[0]['id']==decision['id']
    assert ws.dashboard_snapshot()['metrics']['research_notes']==1
    assert ws.dashboard_snapshot()['metrics']['open_decisions']==1

def test_workspace_validates_area_and_content(isolated_db):
    with pytest.raises(ValueError): ws.save_note('unknown','Título','Conteúdo')
    with pytest.raises(ValueError): ws.save_decision('bci','','Decisão')

def test_dashboard_keeps_bci_and_multimodal_safety_boundaries(isolated_db):
    d=ws.dashboard_snapshot()
    assert d['core']['single_jarvis'] and d['core']['local_first']
    assert d['safety']['neural_hardware_io'] is False
    assert d['safety']['neural_stimulation'] is False
    assert d['safety']['continuous_camera'] is False
