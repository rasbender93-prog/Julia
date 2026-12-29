from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

def test_android_qr_pairing_uses_keystore_and_https():
    activity = (ROOT / "android-native/app/src/main/java/br/jarvis/assistant/MainActivity.kt").read_text()
    store = (ROOT / "android-native/app/src/main/java/br/jarvis/assistant/DeviceSessionStore.kt").read_text()
    setup = (ROOT / "android-native/app/src/main/assets/setup.html").read_text()
    assert "IntentIntegrator" in activity and "jarvis-pair-v1" in activity
    assert "AndroidKeyStore" in store and "AES/GCM/NoPadding" in store
    assert 'uri.scheme != "https"' in activity
    assert "scanPairingQr" in setup and "revokeSession" in setup

def test_android_camera_permission_and_qr_dependency():
    manifest = (ROOT / "android-native/app/src/main/AndroidManifest.xml").read_text()
    gradle = (ROOT / "android-native/app/build.gradle").read_text()
    assert "android.permission.CAMERA" in manifest
    assert "zxing-android-embedded" in gradle

def test_device_self_revocation_route_exists():
    main = (ROOT / "jarvis/main.py").read_text()
    assert '@app.delete("/api/v4/device-session/self")' in main
    assert "device_session_revoke_self" in main

def test_release_workflow_targets_62():
    workflow = (ROOT / ".github/workflows/validate-julia.yml").read_text()
    assert "v6.8.*" in workflow and "JARVIS-Android-6.8" in workflow and "JARVIS-Windows-6.8" in workflow

def test_self_revocation_revokes_only_the_calling_session(tmp_path, monkeypatch):
    from jarvis import device_sync
    from jarvis.main import device_session_revoke_self
    monkeypatch.setattr(device_sync, "DB", tmp_path / "sessions.sqlite")
    code = device_sync.create_pairing_code()["code"]
    paired = device_sync.redeem_pairing_code(code, "Android test", "test-client")
    result = device_session_revoke_self("Bearer " + paired["session_token"])
    assert result["revoked"] is True
    assert device_sync.authenticate_device(paired["session_token"]) is None


def test_android_qr_endpoint_rejects_plain_http():
    from fastapi import HTTPException
    from jarvis.main import devices_pairing_qr, PairingQRRequest
    try:
        devices_pairing_qr(PairingQRRequest(server_url="http://192.168.1.10:8765"), True)
    except HTTPException as exc:
        assert exc.status_code == 400
        assert "HTTPS" in str(exc.detail)
    else:
        raise AssertionError("QR Android não deve aceitar HTTP sem TLS.")


def test_android_client_has_authenticated_incremental_sync_and_review_ui():
    activity = (ROOT / "android-native/app/src/main/java/br/jarvis/assistant/MainActivity.kt").read_text()
    setup = (ROOT / "android-native/app/src/main/assets/setup.html").read_text()
    assert '"/api/v4/device-session/sync/pull?cursor=' in activity
    assert '"/api/v4/device-session/sync/push"' in activity
    assert 'setRequestProperty("Authorization", "Bearer $token")' in activity
    assert 'put("pending_remote", pending)' in activity
    assert "syncPushQueued" in activity and "syncPull" in activity
    assert "Marcar como revisado" in setup
    assert "Guardar nota offline" in setup


def test_webview_navigation_is_restricted_to_exact_https_origin():
    activity = (ROOT / "android-native/app/src/main/java/br/jarvis/assistant/MainActivity.kt").read_text()
    assert "origin != allowedOrigin" in activity
    assert "uri.scheme != \"https\"" in activity
    assert "originOf(server)" in activity


def test_pairing_redeem_requires_https(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from jarvis import device_sync
    from jarvis.main import app
    monkeypatch.setattr(device_sync, "DB", tmp_path / "pairing.sqlite")
    code = device_sync.create_pairing_code()["code"]
    client = TestClient(app, base_url="http://testserver")
    response = client.post("/api/v4/devices/pair", json={"code": code, "device_name": "Android"})
    assert response.status_code == 400
    assert "HTTPS" in response.text


def test_pairing_redeem_accepts_https(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from jarvis import device_sync
    from jarvis.main import app
    monkeypatch.setattr(device_sync, "DB", tmp_path / "pairing_https.sqlite")
    code = device_sync.create_pairing_code()["code"]
    client = TestClient(app, base_url="https://testserver")
    response = client.post("/api/v4/devices/pair", json={"code": code, "device_name": "Android HTTPS"})
    assert response.status_code == 200
    assert response.json()["device_id"]
    assert response.json()["session_token"]
