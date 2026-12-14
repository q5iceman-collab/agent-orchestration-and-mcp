"""Check the online notes server (the containers must be running).

Run:  docker compose -f online.yaml up -d --build --wait
      uv run test_online.py                      (checks http://127.0.0.1:8000/mcp)
      uv run test_online.py https://YOUR-TUNNEL.trycloudflare.com/mcp   (also checks the tunnel)
Reads NOTES_API_KEY from .env. Only reads notes; it saves nothing.
"""
import asyncio
import os
import sys

import httpx2
from dotenv import load_dotenv

from mcp import Client
from mcp.client.streamable_http import streamable_http_client

load_dotenv()
KEY = os.environ["NOTES_API_KEY"]
URLS = ["http://127.0.0.1:8000/mcp"] + sys.argv[1:]
results = []


def check(name, ok):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name)


async def check_url(url: str) -> None:
    print(f"--- {url}")
    check("no key: 401", httpx2.post(url, json={}).status_code == 401)
    check("wrong key: 401", httpx2.post(url, json={}, headers={"Authorization": "Bearer wrong"}).status_code == 401)
    check("key in the URL does not work: 401", httpx2.post(f"{url}?key={KEY}", json={}).status_code == 401)
    if url.startswith("http://127.0.0.1"):
        # Behind a tunnel the Host header is a random name; the server must not answer 421.
        hello = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2026-07-28", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}}
        reply = httpx2.post(url, json=hello, headers={
            "Host": "any-name.trycloudflare.com", "Authorization": f"Bearer {KEY}",
            "Accept": "application/json, text/event-stream"})
        check(f"random Host name accepted (got {reply.status_code}, not 421)", reply.status_code == 200)
    headers = {"Authorization": f"Bearer {KEY}"}
    async with httpx2.AsyncClient(headers=headers, timeout=httpx2.Timeout(30.0, read=60.0)) as http:
        async with Client(streamable_http_client(url, http_client=http)) as client:
            names = sorted(t.name for t in (await client.list_tools()).tools)
            check("with the key: three tools", names == ["add_search_key", "save_note", "search_notes"])
            tea = await client.read_resource("notes://tea")
            check("with the key: read notes://tea", "Green tea" in tea.contents[0].text)


async def main() -> None:
    for url in URLS:
        await check_url(url)
    print(f"{sum(results)}/{len(results)} checks passed")
    sys.exit(0 if all(results) else 1)


asyncio.run(main())
