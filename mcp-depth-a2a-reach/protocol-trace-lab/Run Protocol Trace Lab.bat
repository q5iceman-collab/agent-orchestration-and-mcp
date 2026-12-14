@echo off
cd /d "%~dp0"
where uv >nul 2>nul || (echo Install uv from https://docs.astral.sh/uv/ then reopen this launcher. & pause & exit /b 1)
uv run --locked --python 3.12 trace_lab.py
if errorlevel 1 pause
