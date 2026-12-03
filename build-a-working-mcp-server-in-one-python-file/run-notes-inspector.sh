#!/bin/sh
# Mac or Linux: open the Research Notes server (notes_server.py) in the MCP Inspector.
# Run from this folder:  sh run-notes-inspector.sh
cd "$(dirname "$0")"
if ! command -v uv >/dev/null 2>&1; then echo "uv is not installed. Install it from docs.astral.sh/uv and open a new Terminal."; exit 1; fi
if ! command -v node >/dev/null 2>&1; then echo "Node.js is not installed. Install the current LTS from nodejs.org and open a new Terminal."; exit 1; fi
echo "Node.js $(node -v)"
echo "Starting the Inspector with notes_server.py. Open the link it prints. Press Ctrl+C here to stop it."
exec npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
