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
if not exist ".venv" (
  echo Run Start Graph Demo.bat once to prepare the environment before resuming.
  pause
  popd
  exit /b 1
)
uv run python team_graph.py resume
pause
popd
