@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
pushd "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (echo Install uv from https://docs.astral.sh/uv/getting-started/installation/ then try again.& pause & popd & exit /b 1)
set "COURSE_KEY=%~dp0..\..\..\.env\.env"
if not exist "%COURSE_KEY%" if not exist ".env" (echo Double-click Setup Gemini Key.bat first.& pause & popd & exit /b 1)
echo Preparing the locked environment and running the live CrewAI demo...
uv sync
if errorlevel 1 (echo Setup failed. Check your internet connection and try again.& pause & popd & exit /b 1)
uv run python crew_team.py
if errorlevel 1 (echo The demo did not finish. Check the error above and your Gemini quota.& pause & popd & exit /b 1)
uv run python compare_lines.py
pause
popd
