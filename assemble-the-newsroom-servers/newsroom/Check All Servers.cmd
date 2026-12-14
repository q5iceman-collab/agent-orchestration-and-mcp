@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run Setup Servers and Inspector first.& pause & exit /b 1)
".venv\Scripts\python.exe" check_servers.py
pause
