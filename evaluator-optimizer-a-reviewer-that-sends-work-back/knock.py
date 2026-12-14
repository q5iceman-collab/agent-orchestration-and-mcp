"""Knock on the protected server without a token, then read its protected resource metadata.

Start Keycloak and the server first (uv run notes_server.py --auth). Then run:  uv run knock.py
"""
import json

import httpx2

URL = "http://127.0.0.1:8000/mcp"

reply = httpx2.post(URL)  # no Authorization header: no wristband
print(reply.status_code, reply.reason_phrase)
header = reply.headers["www-authenticate"]
print("WWW-Authenticate:", ",\n    ".join(header.split(", ")))

metadata_url = header.split('resource_metadata="')[1].rstrip('"')
print("\nGET", metadata_url)
print(json.dumps(httpx2.get(metadata_url).json(), indent=2))
