"""Check a Claude Desktop config before you restart the app.

Usage:  python check_config.py path/to/claude_desktop_config.json
It tells you if the JSON is valid, and if every folder listed for a server exists.
"""
import json
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("Usage: python check_config.py path/to/claude_desktop_config.json")

path = Path(sys.argv[1]).expanduser()
try:
    config = json.loads(path.read_text(encoding="utf-8-sig"))
except FileNotFoundError:
    sys.exit(f"No file at {path}")
except json.JSONDecodeError as e:
    sys.exit(f"The JSON is broken at line {e.lineno}, column {e.colno}: {e.msg}. Check commas, quotes and braces.")

servers = config.get("mcpServers", {})
if not servers:
    sys.exit("The JSON is valid, but it has no mcpServers block yet.")

problems = 0
for name, entry in servers.items():
    print(f"Server: {name}")
    print(f"  command: {entry.get('command')}")
    for arg in entry.get("args", []):
        looks_like_path = ("\\" in arg or "/" in arg) and not arg.startswith(("@", "-"))
        if looks_like_path:
            ok = Path(arg).is_dir()
            print(f"  folder: {arg} -> {'found' if ok else 'NOT FOUND'}")
            problems += 0 if ok else 1
print("All good. Now quit Claude fully and open it again." if problems == 0 else f"{problems} folder(s) not found. Fix the path, then check again.")
sys.exit(1 if problems else 0)
