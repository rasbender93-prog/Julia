@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m jarvis.weekly_review
pause
