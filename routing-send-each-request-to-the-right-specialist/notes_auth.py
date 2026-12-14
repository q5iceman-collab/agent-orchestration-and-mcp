"""The lock for Research Notes: check the token on every request.

Keycloak (the authorization server) signs people in and issues tokens.
Our notes server (the resource server) only checks them.
"""
import asyncio

import httpx2
import jwt

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings

# Who issues the tokens: the notes-demo realm in our local Keycloak.
ISSUER = "http://localhost:8080/realms/notes-demo"
METADATA_URL = "http://localhost:8080/.well-known/oauth-authorization-server/realms/notes-demo"

# Our server's address. A token must be issued for exactly this address.
SERVER_URL = "http://127.0.0.1:8000/mcp"
SCOPE = "mcp:tools"


class KeycloakTokenVerifier(TokenVerifier):
    def __init__(self) -> None:
        metadata = httpx2.get(METADATA_URL).raise_for_status().json()
        if metadata["issuer"] != ISSUER:
            raise RuntimeError(f"Unexpected issuer: {metadata['issuer']}")
        self.keys = jwt.PyJWKClient(metadata["jwks_uri"], timeout=5)

    async def verify_token(self, token: str) -> AccessToken | None:
        try:
            key = await asyncio.to_thread(self.keys.get_signing_key_from_jwt, token)
            # Checks the signature, who issued it, who it is for, and that it hasn't expired.
            claims = jwt.decode(
                token, key, algorithms=["RS256"], issuer=ISSUER, audience=SERVER_URL,
                leeway=30, options={"require": ["exp"]},
            )
        except jwt.PyJWKClientConnectionError:
            raise  # Keycloak is down: that's an outage, not a bad token
        except jwt.PyJWTError:
            return None  # bad token: the client gets a 401
        return AccessToken(
            token=token,
            client_id=claims.get("azp", ""),
            scopes=claims.get("scope", "").split(),
            expires_at=int(claims["exp"]),
            resource=SERVER_URL,
            subject=claims.get("sub"),
            claims=claims,
        )


# What the server tells clients: where to log in, and which scope to ask for.
LOGIN_SETTINGS = AuthSettings.model_validate({
    "issuer_url": ISSUER,
    "resource_server_url": SERVER_URL,
    "required_scopes": [SCOPE],
    "validate_token_resource": True,
})
