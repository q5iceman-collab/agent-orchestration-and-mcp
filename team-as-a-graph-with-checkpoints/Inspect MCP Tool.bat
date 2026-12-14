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
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is required for MCP Inspector. Install a supported version from https://nodejs.org/en/download and reopen this launcher.
  pause
  popd
  exit /b 1
)
echo Starting the local MCP Inspector. Keep it on this computer and close it when finished.
npx -y @modelcontextprotocol/inspector uv run python notes_server.py
pause
popd
