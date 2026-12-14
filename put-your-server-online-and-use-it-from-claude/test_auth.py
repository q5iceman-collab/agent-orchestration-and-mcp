"""Check the OAuth setup end to end (Keycloak must be running: docker compose up).

Starts its own protected server on port 8000, so stop any other one first.
Run:  uv run test_auth.py
The login form is filled in by this script with the demo user from the realm file.
"""
import asyncio
import html
import re
import subprocess
import sys
import threading
import time
import webbrowser

import httpx

import login_client

DEMO_USER, DEMO_PASSWORD = "student", "demo-pass-123"  # demo values from keycloak/notes-demo-realm.json
URL = login_client.SERVER_URL
results = []


def check(name, ok):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name)


def fill_login_form(auth_url: str) -> None:
    """Act like the browser: open the login page, sign in, follow the redirect."""
    time.sleep(0.5)
    with httpx.Client(follow_redirects=True, timeout=20) as web:
        page = web.get(auth_url)
        action = html.unescape(re.search(r'action="([^"]+)"', page.text).group(1))
        # Keycloak marks its cookies Secure; browsers still send them to localhost, so pass them on by hand.
        cookie = "; ".join(f"{c.name}={c.value}" for c in web.cookies.jar)
        done = web.post(action, data={"username": DEMO_USER, "password": DEMO_PASSWORD},
                        headers={"Cookie": cookie}, follow_redirects=False)
        web.get(done.headers["location"])


webbrowser.open = lambda url, *a, **k: threading.Thread(target=fill_login_form, args=(url,), daemon=True).start()

server = subprocess.Popen([sys.executable, "notes_server.py", "--auth"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(40):
        try:
            httpx.get("http://127.0.0.1:8000/.well-known/oauth-protected-resource/mcp", timeout=1)
            break
        except httpx.HTTPError:
            time.sleep(0.25)

    r = httpx.post(URL)
    check("401 without a token", r.status_code == 401 and "resource_metadata=" in r.headers.get("www-authenticate", ""))

    prm = httpx.get("http://127.0.0.1:8000/.well-known/oauth-protected-resource/mcp").json()
    check("protected resource metadata names Keycloak and mcp:tools",
          prm["authorization_servers"] == [login_client.ISSUER] and prm["scopes_supported"] == ["mcp:tools"])

    asm = httpx.get("http://localhost:8080/.well-known/oauth-authorization-server/realms/notes-demo").json()
    check("Keycloak metadata: same issuer, PKCE S256", asm["issuer"] == login_client.ISSUER and "S256" in asm["code_challenge_methods_supported"])

    r = httpx.post(URL, headers={"Authorization": "Bearer not-a-real-token", "Content-Type": "application/json"}, json={})
    check("401 for a made-up token", r.status_code == 401)

    asyncio.run(login_client.main())
    claims = __import__("jwt").decode(login_client.storage.tokens.access_token, options={"verify_signature": False})
    check("logged in, token issued for this server", claims["aud"] == URL and "mcp:tools" in claims["scope"].split())
finally:
    server.terminate()
    server.wait()
    notes = login_client.__file__.replace("login_client.py", "notes/tea.md")
    open(notes, "w", encoding="utf-8").write("- Green tea is best brewed at about 80 degrees.\n")

print(f"All {len(results)} checks passed." if all(results) else "Some checks failed.")
sys.exit(0 if all(results) else 1)
