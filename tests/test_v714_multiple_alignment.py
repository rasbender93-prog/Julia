import json
import pytest
from jarvis import database
from jarvis import bioinformatics_v714 as bio

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v714.db'))
    database.init_db(); bio.init_v714()

FASTA = '>alpha\nACGT-ACGT\n>beta\nACGT-ACGT\n>gamma\nACGA-ACGT\n'

def test_status_declares_pre_aligned_and_no_remote_transfer():
    s = bio.status()
    assert s['requires_pre_aligned_sequences'] is True
    assert s['remote_transfer'] is False
    assert s['sequence_persistence'] is False

def test_msa_consensus_and_conservation():
    result = bio.analyze_multiple_alignment(FASTA)
    assert result['record_count'] == 3
    assert result['alignment_length'] == 9
    assert result['consensus'] == 'ACGT-ACGT'
    assert result['columns'][3]['conservation'] == pytest.approx(2/3, abs=1e-5)
    assert result['columns'][4]['gap_fraction'] == 1.0
    assert 0 <= result['mean_conservation'] <= 1
    assert result['mean_entropy_bits'] >= 0

def test_rejects_too_few_records():
    with pytest.raises(ValueError, match='entre 3 e 20'):
        bio.analyze_multiple_alignment('>a\nACG\n>b\nACG\n')

def test_rejects_unequal_lengths():
    with pytest.raises(ValueError, match='mesmo comprimento'):
        bio.analyze_multiple_alignment('>a\nACGT\n>b\nACG\n>c\nACGT\n')

def test_rejects_invalid_symbols_and_oversized_input():
    with pytest.raises(ValueError, match='símbolos'):
        bio.analyze_multiple_alignment('>a\nACGT\n>b\nACGT\n>c\nACG1\n')
    with pytest.raises(ValueError, match='100 KB'):
        bio.analyze_multiple_alignment('A' * 100001)

def test_saves_only_aggregate_metrics_and_hashes(db):
    result = bio.analyze_multiple_alignment(FASTA)
    saved = bio.save_msa_metrics(result)
    assert saved['sequence_data_stored'] is False
    rows = bio.list_msa_runs()
    assert len(rows) == 1
    assert rows[0]['record_count'] == 3
    with database.connect() as conn:
        raw = conn.execute('SELECT metrics_json,input_hashes_json FROM v714_msa_runs').fetchone()
    assert 'ACGT-ACGT' not in raw['metrics_json']
    assert 'ACGT-ACGT' not in raw['input_hashes_json']

def test_ties_are_deterministic():
    result = bio.analyze_multiple_alignment('>a\nA\n>b\nC\n>c\nC\n>d\nA\n')
    assert result['consensus'] == 'A'  # lexical tie-break is deterministic
