from jarvis import cloud_runtime


def test_defaults_to_local_and_does_not_claim_deployment(monkeypatch):
    monkeypatch.delenv("JARVIS_DEPLOYMENT_MODE", raising=False)
    monkeypatch.delenv("JARVIS_PUBLIC_BASE_URL", raising=False)
    result = cloud_runtime.status()
    assert result["deployment_mode"] == "local"
    assert result["remote_service_ready"] is False
    assert result["provisioning_performed"] is False
    assert result["vpn_required"] is True


def test_cloud_mode_still_reports_not_deployed(monkeypatch):
    monkeypatch.setenv("JARVIS_DEPLOYMENT_MODE", "cloud")
    monkeypatch.setenv("JARVIS_PUBLIC_BASE_URL", "https://jarvis.example.invalid")
    result = cloud_runtime.status()
    assert result["cloud_mode_selected"] is True
    assert result["windows_host_required"] is False
    assert result["public_base_url_valid_https"] is True
    assert result["remote_service_state"] == "not_deployed"


def test_rejects_non_https_public_url(monkeypatch):
    monkeypatch.setenv("JARVIS_PUBLIC_BASE_URL", "http://example.invalid")
    assert cloud_runtime.status()["public_base_url_valid_https"] is False


def test_self_hosted_requires_separate_always_on_node(monkeypatch):
    monkeypatch.setenv("JARVIS_DEPLOYMENT_MODE", "self_hosted")
    monkeypatch.delenv("JARVIS_SELF_HOST_ROLE", raising=False)
    result = cloud_runtime.status()
    assert result["self_hosted_mode_selected"] is True
    assert result["self_hosted_topology_configured"] is False
    assert result["windows_host_required"] is False
    assert result["remote_service_ready"] is False
    assert result["provisioning_performed"] is False


def test_self_hosted_node_role_is_configuration_only(monkeypatch):
    monkeypatch.setenv("JARVIS_DEPLOYMENT_MODE", "self_hosted")
    monkeypatch.setenv("JARVIS_SELF_HOST_ROLE", "always_on_node")
    result = cloud_runtime.status()
    assert result["always_on_node_configured"] is True
    assert result["self_hosted_topology_configured"] is True
    assert result["remote_service_state"] == "not_deployed"
    assert result["provisioning_performed"] is False
