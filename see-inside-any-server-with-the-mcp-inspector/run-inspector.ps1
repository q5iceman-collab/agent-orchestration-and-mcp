# Windows: start the MCP Inspector on the filesystem server and the test folder.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File .\run-inspector.ps1
# Optional: give another folder:  .\run-inspector.ps1 -Folder C:\some\folder
param([string]$Folder = 'C:\mcp-demo\sort-me')
if (-not (Test-Path $Folder -PathType Container)) { Write-Host "That folder does not exist: $Folder"; Write-Host "Run make-test-folder.ps1 first."; exit 1 }
$v = (node -v) 2>$null
if (-not $v) { Write-Host "Node.js is not installed or not on PATH. Install the current LTS from nodejs.org and open a new window."; exit 1 }
Write-Host "Node.js $v"
Write-Host "Starting the Inspector. Open the link it prints. Press Ctrl+C here to stop it."
npx -y @modelcontextprotocol/inspector@2.17.0 npx -y @modelcontextprotocol/server-filesystem@2.4.1 $Folder
