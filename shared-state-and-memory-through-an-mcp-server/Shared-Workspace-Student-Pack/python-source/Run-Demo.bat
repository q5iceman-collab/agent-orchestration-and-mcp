@echo off
setlocal
cd /d "%~dp0"
if not exist .env copy .env.example .env >nul
where uv >nul 2>nul || (echo Install the course tools first; see the guide PDF.& pause & exit /b 1)
uv run --project . python agent_team.py
pause
