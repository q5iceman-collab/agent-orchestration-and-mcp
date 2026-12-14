@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
call "Setup Servers and Inspector.cmd"
exit /b
)
".venv\Scripts\python.exe" launch_inspector.py
pause
