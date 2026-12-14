"""Serve Research Notes online: an API key guards every request.

The key comes from the NOTES_API_KEY environment variable, never from code or the URL.
Clients send it in a header:  Authorization: Bearer <your key>
"""
import hmac
import os

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings

API_KEY = os.environ["NOTES_API_KEY"].encode()


class RequireKey:
    """Lets a request in only when it carries the right key."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "http":
            sent = dict(scope["headers"]).get(b"authorization", b"")
            if not hmac.compare_digest(sent, b"Bearer " + API_KEY):
                await send({"type": "http.response.start", "status": 401,
                            "headers": [(b"www-authenticate", b"Bearer"),
                                        (b"content-type", b"text/plain")]})
                await send({"type": "http.response.body", "body": b"Missing or wrong API key"})
                return
        await self.app(scope, receive, send)


def serve_online(server) -> None:
    # The quick tunnel gets a new random host name every time, so the Host check is off.
    # The API key guards every request instead.
    security = TransportSecuritySettings(enable_dns_rebinding_protection=False)
    # Quick tunnels don't support SSE, so every reply is one JSON body.
    app = server.streamable_http_app(json_response=True, transport_security=security)
    uvicorn.run(RequireKey(app), host="0.0.0.0", port=8000)
