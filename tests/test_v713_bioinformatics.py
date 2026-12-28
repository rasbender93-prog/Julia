import json
import pytest
from jarvis import database
from jarvis import bioinformatics_v713 as bio

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v713.db'))
    database.init_db(); bio.init_v713()

def test_resource_catalog_has_official_sources():
    data=bio.list_resources()
    ids={x['id'] for x in data['resources']}
    assert {'ena','uniprot','ensembl','ufpr','usp_eaulas','ebi_training'} <= ids
    assert all(x['url'].startswith('https://') for x in data['resources'])

def test_global_pairwise_alignment_and_identity():
    result=bio.pairwise_align('>a\nACGTACGT','>b\nACGTTCGT','global')
    assert result['mode']=='global'
    assert result['aligned_length'] > 0
    assert 0 <= result['identity_percent'] <= 100
    assert 'score' in result and 'ACGT' in result['alignment']

def test_local_pairwise_alignment():
    result=bio.pairwise_align('TTTACGTAAA','GGGACGTCCC','local')
    assert result['mode']=='local'
    assert result['identity_percent']==100.0

def test_reject_invalid_or_oversized_sequences():
    with pytest.raises(ValueError): bio.pairwise_align('ACGT123','ACGT')
    with pytest.raises(ValueError): bio.pairwise_align('A'*2501,'A')
    with pytest.raises(ValueError): bio.pairwise_align('ACGT','ACGT','other')

def test_alignment_persistence_stores_only_hashes_and_metrics(db):
    result=bio.pairwise_align('ACGTACGT','ACGTTCGT')
    saved=bio.save_alignment(result)
    assert saved['alignment_stored'] is False
    rows=bio.list_alignments()
    assert len(rows)==1
    assert rows[0]['sequence_a_sha256']==result['sequence_a_sha256']
    with database.connect() as conn:
        raw=conn.execute('SELECT result_json FROM v713_alignments').fetchone()[0]
    assert 'ACGTACGT' not in raw

def test_uniprot_search_parses_metadata(monkeypatch):
    class Resp:
        content=b'{"results":[]}'
        def raise_for_status(self): pass
        def json(self): return {'results':[{'primaryAccession':'P00001','proteinDescription':{'recommendedName':{'fullName':{'value':'Demo protein'}}},'organism':{'scientificName':'Demo species'},'sequence':{'length':123}}]}
    monkeypatch.setattr(bio.requests,'get',lambda *a,**k:Resp())
    result=bio.search_database('uniprot','demo protein',10)
    assert result['count']==1
    assert result['results'][0]['accession']=='P00001'
    assert result['metadata_only'] is True

def test_ena_search_parses_metadata(monkeypatch):
    class Resp:
        content=b'[]'
        def raise_for_status(self): pass
        def json(self): return [{'accession':'AB123','description':'demo','scientific_name':'Demo species','length':'90'}]
    monkeypatch.setattr(bio.requests,'get',lambda *a,**k:Resp())
    result=bio.search_database('ena','demo',5)
    assert result['results'][0]['url'].endswith('AB123')

def test_remote_search_allowlist_and_query_validation():
    with pytest.raises(ValueError): bio.search_database('other','test')
    with pytest.raises(ValueError): bio.search_database('uniprot','x')
