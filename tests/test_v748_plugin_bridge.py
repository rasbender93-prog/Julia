import pytest
from jarvis import plugin_bridge as bridge

def test_catalog_lists_installed_plugin_capabilities():
    ids={x["plugin_id"] for x in bridge.list_capabilities()}
    assert {"openart","github","notion","canva","tinyfish","ai_app_modelune","datacamp"} <= ids

def test_side_effect_requires_explicit_approval():
    result=bridge.plan_integration("openart","generate_asset")
    assert result["status"]=="awaiting_approval" and result["executed"] is False

def test_chatgpt_plugin_is_not_assumed_available_to_local_runtime():
    result=bridge.plan_integration("github","read_repository",user_approved=True)
    assert result["status"]=="adapter_not_configured" and result["executed"] is False

def test_configured_adapter_still_requires_reviewed_contract():
    result=bridge.plan_integration("notion","create_documentation",user_approved=True,local_adapter_configured=True)
    assert result["status"]=="adapter_contract_required" and result["executed"] is False

def test_unknown_and_dangerous_operations_are_rejected():
    with pytest.raises(KeyError): bridge.plan_integration("unknown","generate_asset")
    with pytest.raises(PermissionError): bridge.plan_integration("github","execute_arbitrary_shell",user_approved=True)
    with pytest.raises(PermissionError): bridge.plan_integration("github","delete_remote_data",user_approved=True)

def test_domain_filter_is_specific():
    assert [x["plugin_id"] for x in bridge.list_capabilities("avatar_assets")] == ["openart"]
