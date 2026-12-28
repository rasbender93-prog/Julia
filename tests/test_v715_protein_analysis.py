import pytest
from jarvis.bioinformatics_v715 import analyze_protein, _extract_sequence


def test_basic_protein_descriptors():
    result = analyze_protein(">demo_protein\nACDEFGHIKLMNPQRSTVWY")
    assert result["record_id"] == "demo_protein"
    assert result["sequence_length"] == 20
    assert result["molecular_weight_da"] > 1000
    assert 0 <= result["aromaticity"] <= 1
    assert len(result["sequence_sha256"]) == 64
    assert sum(result["amino_acid_composition_percent"].values()) == pytest.approx(100.0)


def test_plain_sequence_accepted():
    assert _extract_sequence("ACD EFG\nHIK")[0] == "ACDEFGHIK"


def test_multiple_fasta_records_rejected():
    with pytest.raises(ValueError, match="exatamente um"):
        analyze_protein(">a\nACDE\n>b\nFGHI")


@pytest.mark.parametrize("seq", ["", "ACDX", "ACD*EF", "ACD123", "ACD-"])
def test_noncanonical_or_empty_sequences_rejected(seq):
    with pytest.raises(ValueError):
        analyze_protein(seq)


def test_too_long_sequence_rejected():
    with pytest.raises(ValueError, match="excede"):
        analyze_protein("A" * 5001)


def test_raw_sequence_not_in_result():
    seq = "ACDEFGHIKLMNPQRSTVWY"
    result = analyze_protein(seq)
    assert seq not in repr(result)
    assert "sequence_persisted" not in result


def test_saved_history_contains_metrics_and_hash_not_sequence(tmp_path, monkeypatch):
    from jarvis import database
    from jarvis.bioinformatics_v715 import save_protein_metrics, list_protein_analyses
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.sqlite3"))
    sequence = "ACDEFGHIKLMNPQRSTVWY"
    result = analyze_protein(sequence)
    saved = save_protein_metrics(result)
    assert saved["sequence_persisted"] is False
    history = list_protein_analyses()
    assert len(history) == 1
    assert history[0]["sequence_sha256"] == result["sequence_sha256"]
    assert sequence not in repr(history)
