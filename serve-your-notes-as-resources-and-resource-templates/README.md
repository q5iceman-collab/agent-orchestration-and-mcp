# Serve Your Notes as Resources and Resource Templates - resources

You need Python with uv and Node.js (for the MCP Inspector). No API key is needed for this lecture.

## Files for this lecture
- `notes_server.py`: the Research Notes server from the video. It keeps the save_note tool, and adds a resource, notes://list, that lists the topics, and a resource template, notes://{topic}, that reads the notes for one topic.
- `notes/coffee.md` and `notes/tea.md`: the sample notes shown in the video.
- `resources-commands.txt`: every command from the lecture, ready to copy.
- `resources-errors.txt`: the common problems, what they look like, and how to fix them.
- `run-notes-inspector.ps1` (Windows) and `run-notes-inspector.sh` (Mac): start the Inspector with notes_server.py.
- `.env.example`: a pattern for a key file used in earlier lectures. This lecture does not need a key.

Quick start (Windows PowerShell, in this folder):
```
uv sync
npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
```
Then open the link it prints, connect, open the Resources tab, and try list_notes and the read_notes template.
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.