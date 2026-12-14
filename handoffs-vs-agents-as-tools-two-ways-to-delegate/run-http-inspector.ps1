# Windows: open the MCP Inspector on the Research Notes server running over Streamable HTTP.
# 1) In one PowerShell window, start the server:  uv run notes_server.py --http
# 2) In a second window, run this from the project folder:  powershell -ExecutionPolicy Bypass -File .\run-http-inspector.ps1
$v = (node -v) 2>$null
if (-not $v) { Write-Host "Node.js is not installed or not on PATH. Install the current LTS from nodejs.org and open a new window."; exit 1 }
Write-Host "Node.js $v"
Write-Host "Starting the Inspector for http://127.0.0.1:8000/mcp (modern mode). Open the link it prints. Press Ctrl+C here to stop it."
npx -y @modelcontextprotocol/inspector@2.17.0 --server-url http://127.0.0.1:8000/mcp --transport http --protocol-era modern
