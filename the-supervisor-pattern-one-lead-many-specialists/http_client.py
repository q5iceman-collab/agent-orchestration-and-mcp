"""Call the Research Notes server over Streamable HTTP, from Python.

Start the server first, in another terminal:  uv run notes_server.py --http
Then run:                uv run http_client.py
See every POST raw:      uv run http_client.py --wire
"""
import asyncio
import json
import sys

import httpx2

from mcp import Client
from mcp.client.streamable_http import streamable_http_client

URL = "http://127.0.0.1:8000/mcp"
SHOW_WIRE = "--wire" in sys.argv


async def show_request(request):
    """Print each POST: the MCP headers, then the JSON body (without _meta)."""
    h = request.headers
    print(f">>> {request.method} {request.url.path}   MCP-Protocol-Version: {h['mcp-protocol-version']}")
    line = f"    Mcp-Method: {h['mcp-method']}"
    if "mcp-name" in h:
        line += f"   Mcp-Name: {h['mcp-name']}"
    print(line)
    body = json.loads(request.content)
    body.get("params", {}).pop("_meta", None)  # protocol version and client info live here
    print("    body:", json.dumps(body, separators=(",", ":")))


async def show_response(response):
    """Print the status, the content type and the start of the reply."""
    await response.aread()
    print(f"<<< {response.status_code} {response.headers.get('content-type')}")
    print("    " + response.text[:80] + ("..." if len(response.text) > 80 else ""))


async def main():
    hooks = {"request": [show_request], "response": [show_response]} if SHOW_WIRE else {}
    async with httpx2.AsyncClient(
        timeout=httpx2.Timeout(30.0, read=300.0), event_hooks=hooks
    ) as http:
        async with Client(streamable_http_client(URL, http_client=http)) as client:
            tools = await client.list_tools()
            print("Tools:" if SHOW_WIRE else "\nTools:", ", ".join(tool.name for tool in tools.tools))

            result = await client.read_resource("notes://tea")
            print("Tea notes:", result.contents[0].text.strip())


asyncio.run(main())
