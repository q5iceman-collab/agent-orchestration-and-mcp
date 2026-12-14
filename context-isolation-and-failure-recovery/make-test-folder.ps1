# Windows: make the test folder C:\mcp-demo\sort-me with sample files.
# Run from this folder:  powershell -ExecutionPolicy Bypass -File .\make-test-folder.ps1
$dest = 'C:\mcp-demo\sort-me'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Path (Join-Path $PSScriptRoot 'sort-me\*') -Destination $dest -Force
Get-ChildItem $dest | Select-Object Name
