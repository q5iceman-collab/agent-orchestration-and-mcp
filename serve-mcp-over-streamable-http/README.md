# Serve MCP over Streamable HTTP - resources

You need Python with uv, and Node.js for the MCP Inspector. This lecture needs no API key.

## Files for this lecture
- `notes_server.py`: the Research Notes server. `uv run notes_server.py --http` serves it over Streamable HTTP at http://127.0.0.1:8000/mcp; without `--http` it still runs over stdio.
- `http_client.py`: the Python client from the video. It lists the tools and reads the tea notes over HTTP. Add `--wire` to print every raw POST and reply.
- `run-http-inspector.ps1` / `run-http-inspector.sh`: open the MCP Inspector on the HTTP address, in modern mode.
- `test_http.py`: checks everything without typing (`uv run test_http.py`, with the server stopped: the test starts its own).
- `http-call-request.json`: the body for the optional curl request in `http-commands.txt`.
- `http-commands.txt`: every command from this lecture, and the expected output.
- `http-errors.txt`: the common problems, what they look like, and how to fix them.
- `http-notes.txt`: the facts behind the lecture, with their sources.
- `serve-mcp-over-streamable-http-Resource-Guide.pdf`: the step-by-step guide.
- `serve-mcp-over-streamable-http-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder):
```
uv sync
uv run notes_server.py --http
```
Leave that window open. In a second PowerShell window, in the same folder:
```
uv run http_client.py
uv run http_client.py --wire
```
You should see the three tools and the tea notes, then three POST blocks to /mcp (server/discover, tools/list, resources/read), each with a 200 reply.
On a Mac, use Terminal; the commands are the same.

## Files from earlier lectures
- `new_project_server.py`, `new_project_client.py`, `test_new_project.py` and the `new-project-*.txt` files: sampling and roots replaced, from the previous lecture. The Gemini call needs a free key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `sampling-roots-and-long-jobs-in-new-projects-starter.zip`: the starter files from the previous lecture.
- `ask_client.py`, `test_elicitation.py`, `notes/meetings.md` and the `elicitation-*.txt` files: the server that asks the user (form mode and URL mode).
- `two_server_agent.py`, `test_two_server_agent.py`, `two-server-commands.txt` and `two-server-errors.txt`: one agent loop with two servers, from an earlier lecture. These need a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from an earlier lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
