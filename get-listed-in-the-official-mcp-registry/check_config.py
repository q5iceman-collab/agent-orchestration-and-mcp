"""Check an MCP config file before you use it. Works for both formats.

Usage:  python check_config.py path/to/mcp.json
        python check_config.py path/to/claude_desktop_config.json

It tells you if the JSON is valid, which format it uses, and if every folder exists.
  mcpServers          -> Claude Desktop, Cursor, and the .mcp.json file in VS Code
  servers (+ type)    -> the .vscode/mcp.json file in VS Code
"""
import json
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("Usage: python check_config.py path/to/mcp.json")

path = Path(sys.argv[1]).expanduser()
try:
    config = json.loads(path.read_text(encoding="utf-8-sig"))
except FileNotFoundError:
    sys.exit(f"No file at {path}")
except json.JSONDecodeError as e:
    sys.exit(f"The JSON is broken at line {e.lineno}, column {e.colno}: {e.msg}. Check commas, quotes and braces.")

if "mcpServers" in config:
    key, servers = "mcpServers", config["mcpServers"]
elif "servers" in config:
    key, servers = "servers", config["servers"]
else:
    sys.exit("The JSON is valid, but it has neither an mcpServers block nor a servers block yet.")
if not servers:
    sys.exit(f"The {key} block is empty.")
print(f"Format: {key}" + (" (Claude Desktop, Cursor, or .mcp.json in VS Code)" if key == "mcpServers" else " (.vscode/mcp.json in VS Code)"))

problems = 0
for name, entry in servers.items():
    print(f"Server: {name}")
    if key == "servers":
        t = entry.get("type")
        print(f"  type: {t}")
        if t is None:
            print("  note: add a type here, for example stdio. It is the habit this format expects.")
    print(f"  command: {entry.get('command')}")
    for arg in entry.get("args", []):
        looks_like_path = ("\\" in arg or "/" in arg) and not arg.startswith(("@", "-"))
        if looks_like_path:
            ok = Path(arg).is_dir()
            print(f"  folder: {arg} -> {'found' if ok else 'NOT FOUND'}")
            problems += 0 if ok else 1
print("All good." if problems == 0 else f"{problems} problem(s) found. Fix them, then check again.")
sys.exit(1 if problems else 0)
