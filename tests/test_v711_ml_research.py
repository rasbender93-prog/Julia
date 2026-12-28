import pytest
from jarvis import database
from jarvis import ml_research_v711 as ml

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v711.db'))
    database.init_db(); ml.init_v711()

def test_run_experiment_has_separate_splits_and_two_models(db):
    item=ml.run_experiment('Teste ML',samples_per_class=15,seed=12)
    assert item['config']['split']['train'] + item['config']['split']['validation'] + item['config']['split']['test'] == 45
    assert len(item['result']['models'])==2
    assert {m['model'] for m in item['result']['models']}=={'knn_k3','nearest_centroid'}
    for model in item['result']['models']:
        assert 0 <= model['test']['accuracy'] <= 1
        assert model['test']['sample_count'] > 0
        assert set(model['test']['confusion_matrix'])=={'sine','square','synthetic_eeg'}

def test_experiment_is_reproducible(db):
    a=ml.run_experiment('A',samples_per_class=12,seed=99)
    b=ml.run_experiment('B',samples_per_class=12,seed=99)
    assert a['config']==b['config']
    assert a['result']['models']==b['result']['models']

def test_training_normalization_and_methodology_are_documented(db):
    item=ml.run_experiment(samples_per_class=12)
    assert 'training partition' in item['config']['normalization']
    assert 'leave-one-out' in item['result']['methodology']
    assert 'artificiais' in item['result']['notice']

def test_invalid_inputs_rejected(db):
    with pytest.raises(ValueError): ml.run_experiment('',12,1)
    with pytest.raises(ValueError): ml.run_experiment('X',11,1)
    with pytest.raises(ValueError): ml.run_experiment('X',12,-1)

def test_persistence_and_listing(db):
    item=ml.run_experiment('Persistência',12,4)
    assert ml.get_experiment(item['id'])['name']=='Persistência'
    assert ml.list_experiments()[0]['id']==item['id']
