import pytest
from jarvis import database
from jarvis import signal_lab_v79 as lab

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v79.db'))
    database.init_db(); lab.init_v79()

def test_generate_is_deterministic_and_synthetic(db):
    a=lab.generate_synthetic(seed=42)
    b=lab.generate_synthetic(seed=42)
    assert a['samples']==b['samples']
    assert len(a['samples'])==512
    assert 'não representa uma pessoa' in a['notice']

def test_analysis_features_and_filter(db):
    signal=[1.0,-1.0]*32
    result=lab.analyze_signal(signal,64,2)
    assert result['sample_count']==64
    assert result['rms'] >= 0
    assert result['zero_crossings'] > 0
    assert len(result['spectrum']) > 0

def test_experiment_persistence(db):
    item=lab.create_experiment('Teste repetível',seed=11)
    assert lab.get_experiment(item['id'])['name']=='Teste repetível'
    assert lab.list_experiments()[0]['id']==item['id']

def test_reject_invalid_ranges(db):
    with pytest.raises(ValueError): lab.generate_synthetic('hardware_eeg')
    with pytest.raises(ValueError): lab.generate_synthetic(sample_rate=8)
    with pytest.raises(ValueError): lab.analyze_signal([float('nan')]*16,128)
    with pytest.raises(ValueError): lab.analyze_signal([0.0]*16,128,99)
