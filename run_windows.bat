@echo off
cd /d "%~dp0"
call "%~dp0Instalar-JARVIS.bat"
if errorlevel 1 exit /b 1
call "%~dp0Iniciar-JARVIS.bat"
