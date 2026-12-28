import pytest
from jarvis.finance_education import compound_scenario, finance_status
from jarvis.unified.departments import classify, BY_ID

def test_finance_department_registered_and_classified():
    assert "finance_education" in BY_ID
    assert classify("Explique juros compostos e inflação") == "finance_education"

def test_compound_scenario_is_hypothetical_and_no_asset_recommendation():
    result = compound_scenario(1000, 100, 5, 10, 0.5, 3)
    assert result["scenario_type"] == "hypothetical_educational_calculation"
    assert result["results"]["total_contributed"] == 13000
    assert "Não utiliza ativos reais" in result["limitations"][-1]

def test_compound_scenario_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        compound_scenario(-1, 100, 5, 10)
    with pytest.raises(ValueError):
        compound_scenario(1000, 100, 5, 0)

def test_finance_capability_excludes_live_trading():
    status = finance_status()
    assert status["real_brokerage_connections"] is False
    assert status["live_orders"] is False
    assert status["personalized_buy_sell_recommendations"] is False

def test_external_capabilities_are_discovery_only():
    from jarvis.unified.external_capabilities import external_capability_status
    status = external_capability_status()
    assert status["integration_policy"].startswith("Adapters discover")
    assert status["camofox"]["stealth_fingerprint_spoofing"] is False
