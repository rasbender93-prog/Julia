from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_android_call_safety_is_manual_and_local_only():
    activity = (ROOT / 'android-native/app/src/main/java/br/jarvis/assistant/MainActivity.kt').read_text()
    setup = (ROOT / 'android-native/app/src/main/assets/setup.html').read_text()
    manifest = (ROOT / 'android-native/app/src/main/AndroidManifest.xml').read_text()
    assert 'analyzeCallDescription' in activity
    analyzer = (ROOT / 'android-native/app/src/main/java/br/jarvis/assistant/CallSafetyAnalyzer.kt').read_text()
    assert 'Análise local do texto digitado; nada é enviado ou armazenado.' in analyzer
    assert 'Analisar sinais de possível golpe' in setup
    assert 'READ_CALL_LOG' not in manifest
    assert 'READ_CONTACTS' not in manifest
    assert 'RECORD_AUDIO' not in manifest
    assert 'ANSWER_PHONE_CALLS' not in manifest
    assert 'CALL_PHONE' not in manifest


def test_runtime_sync_key_is_not_bundled_or_tracked():
    ignore = (ROOT / '.gitignore').read_text()
    assert 'data/device_transport.key' in ignore
    # The runtime may create this file during tests; packaging must exclude it.


def test_android_and_workflow_versions_are_65():
    gradle = (ROOT / 'android-native/app/build.gradle').read_text()
    workflow = (ROOT / '.github/workflows/release-builds.yml').read_text()
    main = (ROOT / 'jarvis/main.py').read_text()
    assert "versionName '7.49.0'" in gradle and 'versionCode 749' in gradle
    assert 'v6.8.*' in workflow and 'JARVIS-Android-6.8' in workflow
    assert 'JARVIS 6.8' in main


def test_call_screen_repo_assessment_is_documented():
    doc = (ROOT / 'JARVIS_6_4_CALL_SAFETY_AND_RELIABILITY.md').read_text()
    assert 'estágio alpha' in doc
    assert 'não é uma biblioteca Android' in doc
    assert 'Twilio' in doc
