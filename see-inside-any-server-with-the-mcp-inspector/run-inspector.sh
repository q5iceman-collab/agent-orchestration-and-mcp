#!/bin/sh
# Mac or Linux: start the MCP Inspector on the filesystem server and the test folder.
# Run from this folder:  sh run-inspector.sh
# Optional: give another folder:  sh run-inspector.sh /some/folder
folder="${1:-$HOME/mcp-demo/sort-me}"
if [ ! -d "$folder" ]; then echo "That folder does not exist: $folder"; echo "Run make-test-folder.sh first."; exit 1; fi
if ! command -v node >/dev/null 2>&1; then echo "Node.js is not installed. Install the current LTS from nodejs.org and open a new Terminal."; exit 1; fi
echo "Node.js $(node -v)"
echo "Starting the Inspector. Open the link it prints. Press Ctrl+C here to stop it."
exec npx -y @modelcontextprotocol/inspector@2.17.0 npx -y @modelcontextprotocol/server-filesystem@2.4.1 "$folder"
