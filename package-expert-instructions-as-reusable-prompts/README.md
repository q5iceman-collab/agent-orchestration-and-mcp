# Package Expert Instructions as Reusable Prompts - resources

You need Python with uv and Node.js (for the MCP Inspector). No API key is needed for this lecture.

## Files for this lecture
- `notes_server.py`: the Research Notes server from the video. It keeps the save_note tool and the notes resources, and adds two prompts, summarize-notes and draft-outline. Each prompt takes a topic and a length, and returns a ready-made request with your saved notes inside.
- `notes/coffee.md` and `notes/tea.md`: the sample notes shown in the video.
- `prompts-commands.txt`: every command from the lecture, ready to copy.
- `prompts-errors.txt`: the common problems, what they look like, and how to fix them.
- `test_prompts.py`: checks the prompts without a browser (`uv run test_prompts.py`).
- `run-notes-inspector.ps1` (Windows) and `run-notes-inspector.sh` (Mac): start the Inspector with notes_server.py.
- `.env.example`: a pattern for a key file used in earlier lectures. This lecture does not need a key.

Quick start (Windows PowerShell, in this folder):
```
uv sync
npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
```
Then open the link it prints, connect, open the Prompts tab, and try summarize-notes and draft-outline.
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.