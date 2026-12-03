"""First check for any server: list its tools and call one tool, using the Inspector's command-line mode.

Usage:  python inspector_check.py [folder]
Starts the filesystem server on the folder (default: the sort-me folder next to this file),
lists its tools, calls list_directory on the folder, and says PASS or FAIL.
It needs Node.js and an internet connection the first time (npx downloads the packages).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

INSPECTOR = "@modelcontextprotocol/inspector@2.17.0"
SERVER = "@modelcontextprotocol/server-filesystem@2.4.1"

folder = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "sort-me").expanduser().resolve()
if not folder.is_dir():
    sys.exit(f"That folder does not exist: {folder}")
npx = shutil.which("npx")
if not npx:
    sys.exit("npx was not found. Install Node.js (the current LTS) from nodejs.org, then open a new window.")

def inspector(*extra):
    cmd = [npx, "-y", INSPECTOR, "--cli", npx, "-y", SERVER, str(folder), *extra]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = r.stdout
    start = out.find("{")
    try:
        return json.loads(out[start:]) if start >= 0 else None, r
    except json.JSONDecodeError:
        return None, r

tools, r = inspector("--method", "tools/list")
if not tools or "tools" not in tools:
    print("FAIL: the Inspector could not list the tools.")
    print((r.stderr or r.stdout).strip()[-600:])
    sys.exit(1)
names = [t["name"] for t in tools["tools"]]
print(f"Connected. {len(names)} tools, for example: {', '.join(names[:4])}")

result, r = inspector("--method", "tools/call", "--tool-name", "list_directory", "--tool-arg", f"path={folder}")
if not result or result.get("isError") or "content" not in result:
    print("FAIL: the list_directory call did not work.")
    print((r.stderr or r.stdout).strip()[-600:])
    sys.exit(1)
print("list_directory returned:")
print(result["content"][0]["text"])
print("PASS: the server answers a tool call.")
