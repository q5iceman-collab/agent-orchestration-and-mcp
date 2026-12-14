@echo off
setlocal
pushd "%~dp0"
where uv >nul 2>nul
if errorlevel 1 (echo Install uv from https://docs.astral.sh/uv/getting-started/installation/ then try again.& pause & popd & exit /b 1)
echo Running the live Google ADK agent and local Notes MCP tool.
uv sync
if errorlevel 1 (echo Setup failed. Check your connection and try again.& pause & popd & exit /b 1)
uv run python run_live_demo.py
if errorlevel 1 (echo Live run failed. Check the guide troubleshooting steps.& pause & popd & exit /b 1)
start "" "%~dp0demo-output\live-adk-trace.html"
popd
endlocal
