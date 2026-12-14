@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run Setup Team.cmd first.& pause & exit /b 1)
if not exist ".env" (echo Copy .env.example to .env and add your Gemini key first.& pause & exit /b 1)
".venv\Scripts\python.exe" run_newsroom.py
pause
