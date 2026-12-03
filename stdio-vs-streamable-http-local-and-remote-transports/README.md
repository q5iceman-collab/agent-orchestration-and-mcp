# Stdio vs Streamable HTTP: Local and Remote Transports

Send the same request to the cafe server two ways, over stdio and over Streamable HTTP, and see that the answer is the same. Only the road the message takes changes.

Open the Resource Guide PDF and follow it step by step. Commands are written for Windows first.

## Files in this folder

- `stdio-vs-streamable-http-local-and-remote-transports-Resource-Guide.pdf` — the step-by-step guide (Windows first). It explains the two transports, how to open two windows, every command to copy and paste, and what each answer means.
- `stdio-vs-streamable-http-local-and-remote-transports-starter.zip` — a zip of the project folder at the end of this lecture.
- `cafe_server.py` — the tiny example server, now with the word `http`: `uv run cafe_server.py http` starts it at http://127.0.0.1:8000.
- `ask_stdio.py` — a small script that starts the cafe server over stdio and sends it three messages.
- `stdio-messages.txt` — the three messages that script sends: the hello, the notice and the tools request.
- `tools-request.json` — the one request sent over HTTP.
- `curl-command-windows.txt` and `curl-command-mac.txt` — the long curl line, ready to copy as one line.
- `agent.py`, `workflow.py`, `hello.py`, `talk_to_server.py`, `list_offers.py`, `cafe-messages.txt` and `mcp-messages.txt` — files from earlier lectures, carried forward in the project.
- `.env.example` — a blank key template. Copy it to `.env` and paste your own key there. Never share `.env`. This lecture needs no key.
- `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, and `src/agent_team/__init__.py` — the course project files.
