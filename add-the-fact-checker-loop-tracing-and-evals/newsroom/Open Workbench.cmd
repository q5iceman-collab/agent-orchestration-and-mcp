@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  call "Setup and Open.cmd"
  exit /b
)
".venv\Scripts\python.exe" workbench.py
pause
