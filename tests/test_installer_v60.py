from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_windows_installer_files_exist():
    for name in ('Install-JARVIS.ps1','Start-JARVIS.ps1','Instalar-JARVIS.bat','Iniciar-JARVIS.bat','Iniciar-JARVIS-Rede-Local.bat'):
        assert (ROOT / name).is_file()

def test_default_launcher_is_loopback_and_lan_requires_confirmation():
    source=(ROOT/'Start-JARVIS.ps1').read_text(encoding='utf-8')
    assert "'127.0.0.1'" in source
    assert "-cne 'SIM'" in source
    assert "'0.0.0.0'" in source

def test_android_guide_clarifies_pwa_not_apk():
    guide=(ROOT/'GUIA_INSTALACAO_FACIL_6_0.md').read_text(encoding='utf-8')
    assert 'não é APK' in guide
    assert 'HTTPS' in guide
    assert 'Adicionar à tela inicial' in guide
