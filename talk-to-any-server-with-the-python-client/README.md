# Talk to Any Server with the Python Client - resources

You need Python with uv. No API key is needed for this lecture.

## Files for this lecture
- `client_demo.py`: the short Python client from the video. It uses the SDK version 2 `Client` class to start the Research Notes server, connect to it, list its tools, and call save_note.
- `test_client.py`: checks the client without watching the screen (`uv run test_client.py`). It runs client_demo.py and puts notes/tea.md back the way it was.
- `client-commands.txt`: every command from this lecture, ready to copy.
- `client-errors.txt`: the common problems, what they look like, and how to fix them.
- `notes_server.py`: the Research Notes server, with the typed result and the clean error from earlier, plus the notes resources and prompts.
- `notes/coffee.md` and `notes/tea.md`: the sample notes.

Quick start (Windows PowerShell, in this folder):
```
uv sync
uv run client_demo.py
```
You should see: Connected to: research-notes, one tool (save_note), and the result of save_note with topic, file, note_count and message.
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `structured-results-clean-errors-and-your-server-in-claude-starter.zip`: the starter files from the previous lecture.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.