@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo          INSTALADOR JARVIS 6.9
echo ==========================================
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 nao foi encontrado.
  echo Abra a pagina oficial para instalar Python 3.11 ou 3.12:
  start "" "https://www.python.org/downloads/windows/"
  echo Marque "Add Python to PATH" durante a instalacao.
  pause
  exit /b 1
)
py -3 -c "import sys; assert sys.version_info >= (3,11)" >nul 2>nul
if errorlevel 1 (
  echo Instale Python 3.11 ou superior pela pagina oficial.
  start "" "https://www.python.org/downloads/windows/"
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-JARVIS.ps1" -CreateShortcut
if errorlevel 1 (
  echo A instalacao encontrou um erro. Consulte a mensagem acima.
  pause
  exit /b 1
)
echo.
echo Instalacao concluida. Use o atalho JARVIS na area de trabalho.
pause
