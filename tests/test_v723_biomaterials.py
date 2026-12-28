from pathlib import Path
import pytest
from jarvis.biomaterials_v723 import catalog, compare

ROOT = Path(__file__).resolve().parents[1]

def test_catalog_contains_five_descriptive_biomaterials():
    data = catalog()
    assert set(data) == {"chitin", "chitosan", "cellulose", "alginate", "pha"}
    assert all(item["research_dimensions"] and item["caveat"] for item in data.values())

def test_compare_requires_two_to_five_distinct_known_materials():
    assert len(compare(["chitin", "chitosan"])["materials"]) == 2
    with pytest.raises(ValueError): compare(["chitin"])
    with pytest.raises(ValueError): compare(["chitin", "chitin"])
    with pytest.raises(ValueError): compare(["chitin", "unknown"])

def test_comparison_does_not_invent_numeric_properties_or_superiority():
    result = compare(["chitin", "chitosan", "alginate"])
    assert "não atribui notas" in result["comparison_policy"]
    assert "Não fornecidas" in result["numeric_properties"]
    assert "síntese ou fabricação" in result["not_for"]

def test_workspace_integrates_comparison_panel():
    html = (ROOT / "jarvis/static/workspace.html").read_text(encoding="utf-8")
    js = (ROOT / "jarvis/static/biomaterials_v723.js").read_text(encoding="utf-8")
    assert 'id="v723-biomaterials"' in html
    assert 'biomaterials_v723.js' in html
    assert '/api/v723/biomaterials/compare' in js
