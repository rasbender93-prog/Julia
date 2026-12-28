import pytest
from jarvis import database
from jarvis import bioinformatics_v712 as bio

@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path/'v712.db'))
    database.init_db(); bio.init_v712()

def test_fasta_analysis_basic_stats(db):
    result=bio.analyze_text('>demo educational\nACGTACGTNN', 'fasta')
    item=result['records'][0]
    assert result['count']==1
    assert item['sequence_type']=='DNA'
    assert item['sequence_length']==10
    assert item['gc_percent']==50.0
    assert item['ambiguous_count']==2
    assert len(item['sequence_sha256'])==64

def test_multiple_fasta_records_and_limits(db):
    result=bio.analyze_text('>a\nACGT\n>b\nGGCC', 'fasta')
    assert result['count']==2
    with pytest.raises(ValueError): bio.analyze_text('>x\nACGT','fastq')
    with pytest.raises(ValueError): bio.analyze_text('x'*1_000_001,'fasta')

def test_genbank_record(db):
    gb='''LOCUS       DEMOSEQ                  12 bp    DNA     linear   UNK 01-JAN-2000\nDEFINITION  educational sequence.\nACCESSION   DEMOSEQ\nVERSION     DEMOSEQ.1\nKEYWORDS    .\nSOURCE      synthetic educational example\n  ORGANISM  synthetic educational example\n            .\nFEATURES             Location/Qualifiers\nORIGIN\n        1 acgtacgtac gt\n//\n'''
    result=bio.analyze_text(gb,'genbank')
    assert result['records'][0]['sequence_length']==12
    assert result['records'][0]['file_format']=='genbank'

def test_save_only_metadata_and_graph_reference(db):
    result=bio.analyze_text('>demo\nACGTACGT','fasta')
    saved=bio.save_analysis(result)
    assert saved['stored_sequence'] is False
    assert saved['count']==1
    records=bio.list_records()
    assert records[0]['sequence_sha256']==result['records'][0]['sequence_sha256']
    assert records[0]['graph_node_id']
    with database.connect() as conn:
        row=conn.execute('SELECT metadata_json FROM v78_graph_nodes WHERE id=?',(records[0]['graph_node_id'],)).fetchone()
    assert row and 'sequence_sha256' in row['metadata_json']

def test_empty_and_invalid_records_rejected(db):
    with pytest.raises(ValueError): bio.analyze_text('','fasta')
    with pytest.raises(ValueError): bio.analyze_text('plain text no fasta header','fasta')
