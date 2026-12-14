# Protect Your Server with OAuth - resources

You need Python with uv, and Docker Desktop for Keycloak, a free authorization server. This lecture needs no API key.
Everything runs on your own computer with demo values only: the Keycloak user is student / demo-pass-123.

## Files for this lecture
- `compose.yaml`: starts Keycloak 26.8.2 in Docker on http://localhost:8080 (`docker compose up -d --wait`) and imports the demo realm.
- `keycloak/notes-demo-realm.json`: the demo realm: one public client (`notes-cli`, no secret), the `mcp:tools` scope, and the demo user `student`.
- `.env.example`: copy it to `.env` and choose your own Keycloak admin password (`KC_ADMIN_PASSWORD`). Never share your .env file.
- `notes_auth.py`: the lock: checks every token (signature, issuer, audience, expiry), and the login settings the server publishes.
- `notes_server.py`: the Research Notes server. `uv run notes_server.py --auth` runs it over HTTP with the lock on; `--http` runs it without a lock, and with no flag it runs over stdio.
- `knock.py`: calls the server without a token, shows the 401 and reads the protected resource metadata.
- `login_client.py`: logs in through Keycloak in your browser, then calls `save_note` with the token. It prints only the first 10 characters of the token.
- `test_auth.py`: checks everything without typing (`uv run test_auth.py`, with Keycloak running and the notes server stopped: the test starts its own).
- `oauth-commands.txt`: the run steps: every command from this lecture, for Windows and Mac, and the expected output.
- `oauth-errors.txt`: the common problems, what they look like, and how to fix them.
- `oauth-notes.txt`: the facts behind the lecture, with their sources.
- `protect-your-server-with-oauth-Resource-Guide.pdf`: the step-by-step guide.
- `protect-your-server-with-oauth-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder, with Docker Desktop running):
```
Copy-Item .env.example .env      # then set your own KC_ADMIN_PASSWORD in .env
uv sync
docker compose up -d --wait
uv run notes_server.py --auth
```
Leave that window open. In a second PowerShell window, in the same folder:
```
uv run knock.py
uv run login_client.py
```
You should see 401 Unauthorized and the metadata, then the Keycloak login page. Sign in as student / demo-pass-123, and the terminal shows Logged in as: student and save_note worked.
When you are done: Ctrl+C in the server window, then `docker compose down`.
On a Mac, use Terminal and `cp .env.example .env`; the other commands are the same.

## Files from earlier lectures
- `http_client.py`, `run-http-inspector.ps1` / `.sh`, `test_http.py`, `http-call-request.json` and the `http-*.txt` files: Streamable HTTP, from the previous lecture.
- `serve-mcp-over-streamable-http-starter.zip`: the starter files from the previous lecture.
- `new_project_server.py`, `new_project_client.py`, `test_new_project.py` and the `new-project-*.txt` files: sampling and roots replaced, from an earlier lecture. The Gemini call needs a free key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `ask_client.py`, `test_elicitation.py`, `notes/meetings.md` and the `elicitation-*.txt` files: the server that asks the user (form mode and URL mode).
- `two_server_agent.py`, `test_two_server_agent.py`, `two-server-commands.txt` and `two-server-errors.txt`: one agent loop with two servers, from an earlier lecture. These need a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from an earlier lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
