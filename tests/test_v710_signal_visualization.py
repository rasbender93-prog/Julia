import pytest
from jarvis import database
from jarvis import signal_lab_v79 as lab
from jarvis import signal_visualization_v710 as viz

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v710.db'))
    database.init_db(); lab.init_v79()

def test_visualization_contains_time_spectrum_and_spectrogram(db):
    item=lab.create_experiment('Senoide para visualização',kind='sine',sample_rate=64,duration=2,seed=5)
    out=viz.visualization(item['id'])
    assert len(out['signal']) == 128
    assert out['spectrum']
    assert out['spectrogram']['frames']
    assert out['summary']['sample_rate_hz']==64
    assert 'artificiais' in out['notice']

def test_compare_two_to_five_experiments(db):
    a=lab.create_experiment('A',kind='sine',seed=1)
    b=lab.create_experiment('B',kind='square',seed=2)
    out=viz.compare_experiments([a['id'],b['id']])
    assert len(out['experiments'])==2
    assert out['experiments'][0]['name']=='A'
    with pytest.raises(ValueError): viz.compare_experiments([a['id']])

def test_visualization_rejects_unknown_experiment(db):
    with pytest.raises(KeyError): viz.visualization('missing')
