# Elicitation: Let a Server Ask the User Mid-Task - resources

You need Python with uv. No API key is needed for this lecture.

## Files for this lecture
- `notes_server.py`: the Research Notes server, now with two tools that ask the user. `search_notes` asks for a date range with a small form (form mode). `add_search_key` sends the user to a secure page instead (URL mode), because an API key is a secret.
- `notes/meetings.md`: sample notes with a date at the start of each line, for search_notes.
- `ask_client.py`: the client from the video. Its `ask_user` function shows the server's question in the terminal and sends back accept, decline or cancel. The SDK `Client` retries the call with your answer for you.
- `test_elicitation.py`: checks everything without typing (`uv run test_elicitation.py`): accept, decline, cancel, a bad date, and URL mode.
- `elicitation-commands.txt`: every command from this lecture, and what to type.
- `elicitation-errors.txt`: the common problems, what they look like, and how to fix them.
- `elicitation-messages.txt`: the real messages behind the demo (input required, the retry, URL mode).
- `elicitation-let-a-server-ask-the-user-mid-task-Resource-Guide.pdf`: the step-by-step guide.
- `elicitation-let-a-server-ask-the-user-mid-task-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder):
```
uv sync
uv run ask_client.py
```
Type 2026-11-10, then 2026-11-30, then y, then y.
You should see: Protocol version: 2026-07-28, the question "Which dates should I search?", then "Found 2 meetings notes, 2026-11-10 to 2026-11-30:" with two notes, then the secure page link and "Finish adding your key in the browser."
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `two_server_agent.py`, `test_two_server_agent.py`, `two-server-commands.txt` and `two-server-errors.txt`: one agent loop with two servers, from the previous lecture. These need a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `connect-many-servers-to-one-agent-loop-starter.zip`: the starter files from the previous lecture.
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from an earlier lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
