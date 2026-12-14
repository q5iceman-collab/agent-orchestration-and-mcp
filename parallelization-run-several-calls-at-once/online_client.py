"""Call the online notes server: first without the key, then with it.

uv run online_client.py https://YOUR-TUNNEL.trycloudflare.com/mcp
The key comes from .env and travels in a header, never in the URL.
"""
import asyncio
import os
import sys

import httpx2
from dotenv import load_dotenv

from mcp import Client
from mcp.client.streamable_http import streamable_http_client

load_dotenv()
URL = sys.argv[1]
KEY = os.environ["NOTES_API_KEY"]


async def main() -> None:
    reply = httpx2.post(URL, json={})  # no key
    print(f"Without the key: {reply.status_code} {reply.reason_phrase}")

    headers = {"Authorization": f"Bearer {KEY}"}
    async with httpx2.AsyncClient(headers=headers, timeout=httpx2.Timeout(30.0, read=300.0)) as http:
        async with Client(streamable_http_client(URL, http_client=http)) as client:
            print("With the key:    connected (key hidden)")
            tools = await client.list_tools()
            print("Tools:          ", ", ".join(t.name for t in tools.tools))
            result = await client.call_tool("save_note", {"topic": "tea", "text": "Matcha is powdered green tea."})
            saved = result.structured_content
            print(f"save_note:       {saved['message']} ({saved['note_count']} notes)")


asyncio.run(main())
