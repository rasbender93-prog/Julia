from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_windows_packaging_sources_exist():
    for path in ('run_desktop.py','JARVIS.spec','packaging/windows/JARVIS.iss','packaging/windows/build.ps1'):
        assert (ROOT / path).is_file()

def test_android_native_client_is_https_only():
    manifest=(ROOT/'android-native/app/src/main/AndroidManifest.xml').read_text()
    activity=(ROOT/'android-native/app/src/main/java/br/jarvis/assistant/MainActivity.kt').read_text()
    assert 'usesCleartextTraffic="false"' in manifest
    assert 'MIXED_CONTENT_NEVER_ALLOW' in activity
    assert 'handler.cancel()' in activity
    assert 'uri.scheme != "https"' in activity

def test_android_project_and_release_workflow_exist():
    assert (ROOT/'android-native/settings.gradle').is_file()
    assert (ROOT/'android-native/app/src/main/assets/setup.html').is_file()
    workflow=(ROOT/'.github/workflows/validate-julia.yml').read_text()
    assert 'assembleDebug' in workflow
    assert 'JARVIS-Windows-6.8' in workflow

def test_release_version_updated():
    main=(ROOT/'jarvis/main.py').read_text()
    html=(ROOT/'jarvis/static/index.html').read_text()
    assert 'version="0.6.8"' in main
    assert 'JARVIS 6.8' in html
