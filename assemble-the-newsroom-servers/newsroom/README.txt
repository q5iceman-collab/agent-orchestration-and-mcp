NEWSROOM SERVERS

1. Extract the ZIP. Keep the newsroom folder as your cumulative capstone.
2. Windows: Python 3.11 with the Python launcher is required. macOS/Linux: see the MACOS AND LINUX COMMANDS section.
3. Double-click Setup Servers and Inspector.cmd. Keep its window open.
4. Follow the included Student Guide PDF: search > fetch > notes > workspace > publishing.
5. Use Inspector Copy Helpers.html for exact inputs. Replace note IDs with YOUR returned ID.
6. Next time use Open Inspector.cmd. Optional repeat check: Check All Servers.cmd.

CONTINUING FROM THE PREVIOUS LESSON
Back up your existing project. Copy the update pack newsroom contents into it, replacing supplied files. Keep your config, agents, settings, workspace and outputs. Setup merges server definitions and preserves your choices. Never copy an authoring .venv between machines.

MACOS AND LINUX COMMANDS (terminal, inside the newsroom folder)
Setup Servers and Inspector.cmd does these steps:
  python3.11 -m venv .venv
  .venv/bin/python -m pip install -r requirements-lock.txt
  .venv/bin/python apply_server_update.py
  .venv/bin/python preflight.py
Open Inspector.cmd does this step. Install Node.js 24.22.1 or newer of the 24.x line first:
  .venv/bin/python connection_config.py
  npx --yes @modelcontextprotocol/inspector@2.18.0 --web --config .inspector-session.json
Check All Servers.cmd does this step:
  .venv/bin/python check_servers.py
No Gemini key is needed for these checks (see .env.example).

VERSION PATH
MCP 2.3.0, mcp.server.MCPServer and mcp.Client. Earlier version-one examples use different APIs. Official Fetch 2026.12.5 shares this v2 SDK path. Inspector 2.18.0 uses the launcher's portable Node 24.22.1. Modern protocol mode is explicit. Use supplied dependency locks.

SCOPE
Live public API tools, persistent notes and drafts, constrained local Markdown publishing. Agent modules remain starter placeholders. Permissions in config are intended grants; dispatcher enforcement, real team model budgets, traces and evals are added in later lessons. No Gemini key or Docker is needed here.

FILES
servers/ = actual tool code; examples/ = public inputs and example draft.
workspace/ = runtime SQLite; outputs/ = saved Markdown; agents/ = cumulative role modules.
.env.example = placeholder key file; no key is needed for this lesson.
Student Guide.pdf = numbered screenshots, practice, example, recovery and source links.
No credentials, runtime databases or installed dependencies are included in this download.
