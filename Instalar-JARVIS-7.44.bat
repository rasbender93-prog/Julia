@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (echo Python 3.11+ nao encontrado.& pause& exit /b 1)
py -3 -m venv .venv || goto erro
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip || goto erro
pip install -r requirements.txt || goto erro
powershell -ExecutionPolicy Bypass -File Diagnostico-JARVIS-7.44.ps1
echo Base instalada. Inicie o servidor para parear Android via QR.
echo Julia 3D requer Blender 4.x instalado separadamente.
pause
exit /b 0
:erro
echo Falha. Consulte o erro acima; bancos e chaves existentes foram preservados.
pause
exit /b 1
