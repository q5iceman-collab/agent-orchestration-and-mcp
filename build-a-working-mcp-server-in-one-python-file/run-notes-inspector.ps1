# Windows: open the Research Notes server (notes_server.py) in the MCP Inspector.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File .\run-notes-inspector.ps1
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) { Write-Host "uv is not installed. Install it from docs.astral.sh/uv and open a new window."; exit 1 }
$v = (node -v) 2>$null
if (-not $v) { Write-Host "Node.js is not installed or not on PATH. Install the current LTS from nodejs.org and open a new window."; exit 1 }
Write-Host "Node.js $v"
Write-Host "Starting the Inspector with notes_server.py. Open the link it prints. Press Ctrl+C here to stop it."
npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
