@echo off
setlocal
cd /d "%~dp0"
uv run --project . mcp dev workspace_server.py
