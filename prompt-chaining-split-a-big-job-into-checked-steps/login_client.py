"""Log in through Keycloak, then call a protected tool on Research Notes.

Start Keycloak:      docker compose up -d --wait
Start the server:    uv run notes_server.py --auth
Then run:            uv run login_client.py
"""
import asyncio
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

import httpx2
import jwt
from pydantic import AnyUrl

from mcp import Client
from mcp.client.auth import AuthorizationCodeResult, OAuthClientProvider
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata, OAuthToken

SERVER_URL = "http://127.0.0.1:8000/mcp"
ISSUER = "http://localhost:8080/realms/notes-demo"
CLIENT_ID = "notes-cli"  # registered in Keycloak ahead of time: a public client, no secret
REDIRECT_URL = "http://127.0.0.1:3030/callback"


class MemoryStorage:
    """Keeps the token in memory. The client I.D. is known up front."""

    def __init__(self) -> None:
        self.tokens: OAuthToken | None = None
        self.client_info = OAuthClientInformationFull(
            client_id=CLIENT_ID, redirect_uris=[AnyUrl(REDIRECT_URL)],
            token_endpoint_auth_method="none", issuer=ISSUER,
        )

    async def get_tokens(self) -> OAuthToken | None:
        return self.tokens

    async def set_tokens(self, tokens: OAuthToken) -> None:
        self.tokens = tokens

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        return self.client_info

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        self.client_info = client_info


async def open_login_page(url: str) -> None:
    print("Opening the Keycloak login page in your browser...")
    webbrowser.open(url)


async def wait_for_login() -> AuthorizationCodeResult:
    """A tiny web page on 127.0.0.1:3030 that catches Keycloak's redirect."""
    got: dict[str, list[str]] = {}

    class Callback(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            got.update(parse_qs(urlparse(self.path).query))
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>Logged in. You can close this tab.</h2>")

        def log_message(self, *args) -> None:
            pass

    with HTTPServer(("127.0.0.1", 3030), Callback) as web:
        while "code" not in got and "error" not in got:
            await asyncio.to_thread(web.handle_request)
    if "error" in got:
        raise RuntimeError(f"Login failed: {got['error'][0]}")
    return AuthorizationCodeResult(
        code=got["code"][0], state=got["state"][0], iss=got.get("iss", [None])[0]
    )


storage = MemoryStorage()
oauth = OAuthClientProvider(
    server_url=SERVER_URL,
    client_metadata=OAuthClientMetadata(
        client_name="Research Notes client", redirect_uris=[AnyUrl(REDIRECT_URL)]
    ),
    storage=storage,
    redirect_handler=open_login_page,
    callback_handler=wait_for_login,
)


async def main() -> None:
    async with httpx2.AsyncClient(auth=oauth, timeout=httpx2.Timeout(30.0, read=300.0)) as http_client:
        async with Client(streamable_http_client(SERVER_URL, http_client=http_client)) as client:
            token = storage.tokens.access_token
            claims = jwt.decode(token, options={"verify_signature": False})  # just to show what's inside
            print(f"Logged in as: {claims.get('preferred_username')}")
            print(f"Token:        {token[:10]}...(hidden)")
            print(f"Issued for:   {claims['aud']}   scope: {claims['scope']}")
            result = await client.call_tool("save_note", {"topic": "tea", "text": "Rooibos has no caffeine."})
            saved = result.structured_content
            print(f"save_note:    {saved['message']} ({saved['note_count']} notes)")


if __name__ == "__main__":
    asyncio.run(main())
