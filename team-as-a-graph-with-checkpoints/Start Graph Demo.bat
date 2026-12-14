@echo off
setlocal
pushd "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (
  echo uv is required. Install it from https://docs.astral.sh/uv/getting-started/installation/ and reopen this launcher.
  pause
  popd
  exit /b 1
)
if not exist ".env" (
  echo No .env file found. Double-click Setup Gemini Key.bat first.
  pause
  popd
  exit /b 1
)
echo Preparing the locked environment, then starting the graph demo...
uv sync
if errorlevel 1 (
  echo Setup did not finish. Check your internet connection and try again.
  pause
  popd
  exit /b 1
)
uv run python team_graph.py start
pause
popd
