from jarvis.unified.departments import classify, BY_ID
from jarvis.unified.router import route_request
from jarvis.unified.policy import evaluate
from jarvis.unified.avatar import DEFAULT_PROFILE

def test_departments_registered():
    assert {"academic", "research", "genetics", "chemistry", "engineering", "medicine", "legal", "reviewer"} <= set(BY_ID)

def test_classification_legal():
    assert classify("Pesquisar jurisprudência e legislação aplicável") == "legal"

def test_classification_academic():
    assert classify("Prepare uma aula para explicar física") == "academic"

def test_legal_route_requires_human_review():
    result = route_request("Elaborar minuta de contrato", "legal")
    assert result["human_review_required"] is True
    assert result["execution"] == "advisory_only"

def test_experiment_execution_blocked():
    assert evaluate("genetics", "execute_experiment").allowed is False

def test_avatar_defaults_match_approved_profile():
    assert DEFAULT_PROFILE["appearance"] == "custom"
    assert DEFAULT_PROFILE["personality"] == "hybrid"
    assert DEFAULT_PROFILE["voice_id"].startswith("pt-br-")
