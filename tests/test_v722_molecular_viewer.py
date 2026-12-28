from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_molecular_viewer_is_integrated_in_workspace():
    html = (ROOT / "jarvis/static/workspace.html").read_text(encoding="utf-8")
    assert 'id="v722-molecular-viewer"' in html
    assert '3Dmol-min.js' in html
    assert 'molecular_viewer_v722.js' in html
    assert 'v722-load-pdb' in html


def test_viewer_supports_public_and_local_structure_formats():
    js = (ROOT / "jarvis/static/molecular_viewer_v722.js").read_text(encoding="utf-8")
    for token in ("files.rcsb.org/download/", "'cif'", "'pdb'", "FileReader", "25*1024*1024"):
        assert token in js


def test_viewer_is_descriptive_not_molecular_design():
    html = (ROOT / "jarvis/static/workspace.html").read_text(encoding="utf-8")
    assert "não executa desenho de compostos" in html
    assert "não são enviados ao servidor" in html
