# PyInstaller spec — generated builds run as a user-level, loopback-only app.
from PyInstaller.utils.hooks import collect_submodules, collect_data_files
from pathlib import Path
root = Path(SPECPATH)
hiddenimports = collect_submodules('jarvis')
datas = [(str(root / 'jarvis' / 'static'), 'jarvis/static')]
datas += collect_data_files('certifi')
a = Analysis(['run_desktop.py'], pathex=[str(root)], binaries=[], datas=datas,
             hiddenimports=hiddenimports, hookspath=[], hooksconfig={}, runtime_hooks=[],
             excludes=['pytest'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='JARVIS',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, disable_windowed_traceback=False)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='JARVIS')
