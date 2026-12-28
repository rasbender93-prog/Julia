import pytest
from jarvis import database
from jarvis.biopolymer_genomics_v717 import status, catalog, objective, topic_map, save_note, list_notes

def test_status_has_safe_scope():
    s=status(); assert s['available'] and s['wet_lab_protocols'] is False
    assert s['organism_engineering'] is False and s['gene_editing_design'] is False

def test_catalog_contains_distinct_polymer_classes():
    d=catalog(); ids={x['id'] for x in d['biopolymers']}
    assert {'bacterial_cellulose','pha','alginate','chitin_chitosan','lignocellulose'} <= ids

def test_filter_searches_polymer_and_hybrid_catalog():
    d=catalog('nanotubos'); assert any(x['id']=='polymer_matrix_existing_cnt' for x in d['biohybrid_relationships'])

def test_objective_is_explicit_and_evidence_traceable():
    o=objective(); assert len(o['success_criteria']) >= 4
    assert 'genômica' in o['title'].lower()

def test_map_distinguishes_genomics_from_material_synthesis():
    m=topic_map('polymer_matrix_existing_graphene')
    assert any('not a direct' in x.lower() or 'not equivalent' in x.lower() or 'not proof' in x.lower() for x in m['interpretation_rules'])

def test_unknown_topic_rejected():
    with pytest.raises(ValueError): topic_map('unknown')

def test_notes_persist_without_sequence_data(tmp_path,monkeypatch):
    monkeypatch.setattr(database,'DB_PATH',str(tmp_path/'test.sqlite3'))
    n=save_note('pha','What does public literature show?','Review-level note.','review',['https://example.org/source'])
    rows=list_notes(); assert rows[0]['id']==n['id'] and rows[0]['source_urls']==['https://example.org/source']

def test_note_validation():
    with pytest.raises(ValueError): save_note('unknown','q','note','review')
    with pytest.raises(ValueError): save_note('pha','q','note','invalid')
