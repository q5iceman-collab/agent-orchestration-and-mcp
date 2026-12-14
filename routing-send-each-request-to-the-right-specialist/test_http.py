"""Check the Research Notes server over Streamable HTTP, without typing anything.

Run:  uv run test_http.py
It starts notes_server.py --http by itself, runs the checks, then stops it.
"""
import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path

import httpx2

from mcp import Client

HERE = Path(__file__).parent
URL = "http://127.0.0.1:8000/mcp"
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "MCP-Protocol-Version": "2026-07-28",
}
META = {
    "io.modelcontextprotocol/protocolVersion": "2026-07-28",
    "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1.0"},
    "io.modelcontextprotocol/clientCapabilities": {},
}
passed = 0


def check(label, ok):
    global passed
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        raise SystemExit(1)
    passed += 1


def wait_for_server():
    for _ in range(60):
        try:
            httpx2.get(URL, timeout=1)
            return
        except Exception:
            time.sleep(0.5)
    raise SystemExit("The server did not start. Is port 8000 already in use?")


async def main():
    async with Client(URL) as client:
        check("modern protocol over HTTP", client.protocol_version == "2026-07-28")
        names = sorted(tool.name for tool in (await client.list_tools()).tools)
        check("three tools listed", names == ["add_search_key", "save_note", "search_notes"])
        tea = (await client.read_resource("notes://tea")).contents[0].text
        check("tea notes read", "Green tea" in tea)

    call = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "search_notes", "arguments": {}, "_meta": META}}
    async with httpx2.AsyncClient() as http:
        r = await http.post(URL, content=json.dumps(call),
                            headers={**HEADERS, "Mcp-Method": "tools/call", "Mcp-Name": "save_note"})
        check("400 when Mcp-Name does not match the body", r.status_code == 400 and r.json()["error"]["code"] == -32020)
        r = await http.post(URL, content=json.dumps(call),
                            headers={**HEADERS, "Mcp-Method": "tools/call", "Mcp-Name": "search_notes",
                                     "Origin": "http://evil.example"})
        check("403 for a web page from another site (Origin check)", r.status_code == 403)


server = subprocess.Popen([sys.executable, str(HERE / "notes_server.py"), "--http"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    wait_for_server()
    asyncio.run(main())
    print(f"All {passed} checks passed.")
finally:
    server.terminate()
    server.wait()
