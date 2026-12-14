# Write Tool Descriptions a Model Gets Right First Time - resources

You need Python with uv, and a Gemini API key. Gemini is used on the free tier here.

## Files for this lecture
- `compare_tools.py`: the script from the video. It holds a vague tool, `do_thing(x)`, and a clear rewrite, `save_note(topic, text)`, and runs the same request through the agent loop in three modes: `vague`, `clear` and `both`.
- `compare-tools-commands.txt`: every command from the lecture, ready to copy.
- `compare-tools-errors.txt`: the common problems, what they look like, and how to fix them.
- `.env.example`: a pattern for your key file. Copy it to `.env` and put your own Gemini key after `GEMINI_API_KEY=`. Never share your `.env` file, and never show it on screen.
- `pyproject.toml` and `uv.lock`: the project. Run `uv sync` once in this folder.

Quick start (Windows PowerShell, in this folder):
```
uv sync
uv run compare_tools.py vague "Please save a note about coffee: Cold brew steeps for about twelve hours."
uv run compare_tools.py clear "Please save a note about coffee: Cold brew steeps for about twelve hours."
uv run compare_tools.py both  "Please save a note about coffee: Cold brew steeps for about twelve hours."
```
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `notes_server.py`, `test_notes_server.py`, `run-notes-inspector.ps1` / `.sh`, `notes-server-commands.txt` and `notes-server-errors.txt`: the Research Notes server and its checks.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
