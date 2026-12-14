# Assignment: Go Live
Section 6: Take Your Server Remote: HTTP, OAuth and the Registry

## Goal
Put your server online and call it from one host with the key kept out of the URL.

## Steps
1. Run the server in its container and start the Cloudflare quick tunnel (docker compose -f online.yaml up -d --build). Find the trycloudflare.com address in the tunnel logs.
2. Store the API key in .env. Test with Python: one call without the key (expect 401) and one with the key in the Authorization header.
3. Add the address to one host: VS Code .mcp.json with the key from an environment variable, or Claude's custom connector with the key pasted into the API key sign-in.
4. Call save_note from the host, then validate your server.json with mcp-publisher validate.
5. Stop it with docker compose down when done.

## What to submit
A screenshot of a successful remote tool call from the host, and the validate output. Blur the address if you like; never show the key.

## Model answer
Expected: the call without a key returns 401; the call with the key lists the three tools and saves a note. In VS Code, the server shows as connected with three tools; in Claude, the connector lists the tools and save_note runs after you allow it. mcp-publisher validate prints that server.json is valid, with remotes type streamable-http, a permanent URL and an Authorization header marked secret, and no key in the file.

## Common mistakes
- Putting the key in the URL (?key=...), where it ends up in logs and history.
- Calling the server with no token or key and treating the 401 as a server bug.
- A server.json that fails the Registry check, such as a description over 100 characters (422).
- Publishing with a quick-tunnel address, which changes every time.

Share your work and questions in the course Q&A.