#!/bin/sh
# Mac or Linux: open the MCP Inspector on the Research Notes server running over Streamable HTTP.
# 1) In one Terminal window, start the server:  uv run notes_server.py --http
# 2) In a second window, run this from the project folder:  sh run-http-inspector.sh
if ! command -v node >/dev/null 2>&1; then echo "Node.js is not installed. Install the current LTS from nodejs.org and open a new Terminal."; exit 1; fi
echo "Node.js $(node -v)"
echo "Starting the Inspector for http://127.0.0.1:8000/mcp (modern mode). Open the link it prints. Press Ctrl+C here to stop it."
exec npx -y @modelcontextprotocol/inspector@2.17.0 --server-url http://127.0.0.1:8000/mcp --transport http --protocol-era modern
