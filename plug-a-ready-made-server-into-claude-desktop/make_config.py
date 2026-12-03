"""Print a ready-to-paste Claude Desktop config for the filesystem server.

Usage:  python make_config.py [folder]
If you give no folder, it uses the sort-me folder next to this file.
The folder must exist. The path is written in absolute form, the way Claude needs it.
"""
import json
import sys
from pathlib import Path

PIN = "@modelcontextprotocol/server-filesystem@2.4.1"

folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "sort-me").expanduser().resolve()
if not folder.is_dir():
    sys.exit(f"That folder does not exist: {folder}")

config = {"mcpServers": {"filesystem": {"command": "npx", "args": ["-y", PIN, str(folder)]}}}
print(json.dumps(config, indent=2))
