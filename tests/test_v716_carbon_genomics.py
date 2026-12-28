import pytest
from jarvis import database
from jarvis.carbon_genomics_v716 import status, catalog, research_map, save_research_note, list_research_notes


def test_status_marks_conceptual_safe_scope():
    s = status()
    assert s['available'] is True
    assert s['wet_lab_protocols'] is False
    assert s['genetic_engineering_design'] is False


def test_catalog_distinguishes_carbonate_from_elemental_carbon():
    d = catalog('calcium carbonate')
    assert len(d['materials']) == 1
    assert 'not an elemental-carbon allotrope' in d['materials'][0]['carbon_form']


def test_graphene_entry_does_not_claim_genome_encodes_graphene():
    m = research_map('graphene')
    assert 'does not encode a graphene sheet directly' in m['material']['genomics_relationship']
    assert len(m['research_questions']) >= 3


def test_unknown_material_rejected():
    with pytest.raises(ValueError):
        research_map('made_up')


def test_notes_persist_without_sequence_or_genetic_construct(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'DB_PATH', str(tmp_path / 'test.sqlite3'))
    note = save_research_note('graphene', 'What is the biological role?', 'Review-only conceptual note.', 'review', ['https://example.org/paper'])
    rows = list_research_notes()
    assert rows[0]['id'] == note['id']
    assert rows[0]['source_urls'] == ['https://example.org/paper']


def test_note_validation():
    with pytest.raises(ValueError):
        save_research_note('unknown', 'q', 'note', 'review')
    with pytest.raises(ValueError):
        save_research_note('graphene', 'q', 'note', 'invalid')
