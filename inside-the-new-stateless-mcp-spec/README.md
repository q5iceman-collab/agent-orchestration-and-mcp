# Inside the New Stateless MCP Spec

Try the newest MCP rules on the cafe server. Ask it who it is with server/discover, order a tea from two copies of it, and see it refuse a version it does not know.

Open the Resource Guide PDF and follow it step by step. Commands are written for Windows first.

## Files in this folder

- `inside-the-new-stateless-mcp-spec-Resource-Guide.pdf` — the step-by-step guide (Windows first). It explains the old hello and session, the new stateless rules, every command to copy and paste, and what each answer means.
- `inside-the-new-stateless-mcp-spec-starter.zip` — a zip of the project folder at the end of this lecture.
- `cafe_server.py` — the tiny example server, now with an optional port: `uv run cafe_server.py http 8001` starts a second copy on port 8001.
- `discover-request.json` — the server/discover request.
- `order-request.json` — the tea order.
- `future-request.json` — a request with a version the server does not know.
- `ask_modern.py` — a helper that reads a request file, adds the new labels and sends it. Optional second word: the port.
- `curl-discover-windows.txt` and `curl-discover-mac.txt` — the long curl line for server/discover, ready to copy as one line.
- `ask_stdio.py`, `stdio-messages.txt`, `tools-request.json`, the curl files from the previous lecture, `agent.py`, `workflow.py`, `hello.py`, `talk_to_server.py`, `list_offers.py`, `cafe-messages.txt` and `mcp-messages.txt` — files from earlier lectures, carried forward in the project.
- `.env.example` — a blank key template. Copy it to `.env` and paste your own key there. Never share `.env`. This lecture needs no key.
- `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, and `src/agent_team/__init__.py` — the course project files.
