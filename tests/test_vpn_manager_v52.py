import pytest
from jarvis import vpn_manager, consent


def test_openvpn_status_is_discovery_only(monkeypatch):
    monkeypatch.setattr(vpn_manager, "_binary_candidates", lambda: [])
    result = vpn_manager.status()
    assert result["binary_detected"] is False
    assert result["execution_enabled"] is False
    assert result["tunnel_state"] == "not_managed"


def test_inspect_profile_reports_endpoint_without_secrets():
    profile = "client\ndev tun\nproto udp\nremote vpn.example.net 1194\nremote-cert-tls server\n"
    result = vpn_manager.inspect_profile(profile)
    assert result["remote_endpoints"] == [{"host":"vpn.example.net", "port":"1194"}]
    assert result["secrets_returned"] is False
    assert result["execution"] == "not_performed"


def test_inspector_flags_sensitive_directives_and_never_echoes_key():
    profile = "client\nmanagement 0.0.0.0 7505\n<key>\nVERY_SECRET_KEY\n</key>\n"
    result = vpn_manager.inspect_profile(profile)
    assert "management" in result["sensitive_directives"]
    assert any("chave privada" in x.lower() for x in result["warnings"])
    assert "VERY_SECRET_KEY" not in str(result)


def test_profile_size_limit():
    with pytest.raises(ValueError):
        vpn_manager.inspect_profile("x" * (vpn_manager.MAX_PROFILE_BYTES + 1))


def test_vpn_consent_category_requires_explicit_approval(tmp_path, monkeypatch):
    monkeypatch.setattr(consent, "DB", tmp_path/"consents.sqlite3")
    req=consent.create_request("vpn_access", "enroll_device", "Autorizar dispositivo de teste")
    with pytest.raises(PermissionError):
        consent.authorize_execution(req["id"], "vpn_access")
    assert consent.decide(req["id"], True)["status"] == "approved"
    assert consent.authorize_execution(req["id"], "vpn_access")["execution"] == "not_performed"
