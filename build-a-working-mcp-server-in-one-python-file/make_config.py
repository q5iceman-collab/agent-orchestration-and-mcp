"""Print a ready-to-paste config for the filesystem server, in either format.

Usage:  python make_config.py [folder] [--format vscode|mcpservers]
  vscode      (default) the .vscode/mcp.json shape: "servers" with a "type" field
  mcpservers  the Claude Desktop / Cursor shape, also used by .mcp.json in VS Code
If you give no folder, it uses the sort-me folder next to this file.
The folder must exist. The path is written in absolute form.
"""
import json
import sys
from pathlib import Path

PIN = "@modelcontextprotocol/server-filesystem@2.4.1"

args = sys.argv[1:]
fmt = "vscode"
if "--format" in args:
    i = args.index("--format")
    try:
        fmt = args[i + 1].lower()
    except IndexError:
        sys.exit("Give a format after --format: vscode or mcpservers")
    del args[i:i + 2]
if fmt not in ("vscode", "mcpservers"):
    sys.exit("The format must be vscode or mcpservers")

folder = Path(args[0] if args else Path(__file__).parent / "sort-me").expanduser().resolve()
if not folder.is_dir():
    sys.exit(f"That folder does not exist: {folder}")

entry = {"command": "npx", "args": ["-y", PIN, str(folder)]}
if fmt == "vscode":
    config = {"servers": {"filesystem": {"type": "stdio", **entry}}}
else:
    config = {"mcpServers": {"filesystem": entry}}
print(json.dumps(config, indent=2))
