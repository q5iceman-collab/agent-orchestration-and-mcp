# Build a Working MCP Server in One Python File - resources

Everything here is free. No API key and no account are needed for this lecture.
You need Python with uv, and Node.js for the Inspector.

## Files for this lecture
- `notes_server.py`: the Research Notes server from the video. One file, one tool, `save_note(topic, text)`. It adds the note as a line in `notes/<topic>.md` next to the file.
- `test_notes_server.py`: a quick PASS / FAIL check with no Node.js. It starts the server, prints the tool's description and input schema, saves a test note to `notes/test.md`, and checks the file. `uv run test_notes_server.py`
- `run-notes-inspector.ps1` (Windows) or `run-notes-inspector.sh` (Mac): opens `notes_server.py` in the MCP Inspector, with the version we tested.
- `notes-server-commands.txt`: every command from the lecture, ready to copy, including the Inspector's command-line mode.
- `notes-server-errors.txt`: the common problems, what they look like, and how to fix them.
- `pyproject.toml` and `uv.lock`: the project, with the MCP Python SDK v2 (`mcp>=2.3.0`). Run `uv sync` once in this folder.

Quick start:
```
uv sync
npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
```

## Files from the Inspector lecture
- `make-test-folder.ps1` (Windows) or `make-test-folder.sh` (Mac): makes the test folder `C:\mcp-demo\sort-me` (Mac: `~/mcp-demo/sort-me`) from the sample files in `sort-me/`.
- `run-inspector.ps1` (Windows) or `run-inspector.sh` (Mac): starts the Inspector on the filesystem server and your test folder, with the versions we tested.
- `inspector-commands-windows.txt` and `inspector-commands-mac.txt`: every command from the lecture, ready to copy, including command-line mode.
- `inspector-config-windows.json` and `inspector-config-mac.json`: the server in the `mcpServers` shape, for `--config`. On a Mac, change `YOURNAME`.
- `inspector_check.py`: a one-file check. It lists the server's tools, calls `list_directory`, and says PASS or FAIL. `python inspector_check.py`
- `inspector-errors.txt`: what the common problems look like and how to fix them.
- `sort-me/`: the sample files (text, markdown, csv, a tiny pdf, two tiny images).

## Files from earlier lectures
The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, the curl files, `pyproject.toml` and `uv.lock`. Run the project with `uv run`. `.env.example` is only a pattern: copy it to `.env` yourself if you need it, and never share your `.env`.
