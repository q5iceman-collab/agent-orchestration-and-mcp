@echo off
cd /d "%~dp0"
if not exist ".env" (echo Copy .env.example to .env and add your Gemini key first.& pause & exit /b 1)
".venv\Scripts\python.exe" -m agents.fact_checker
pause
