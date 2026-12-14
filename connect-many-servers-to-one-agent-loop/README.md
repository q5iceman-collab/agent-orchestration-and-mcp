# Connect Many Servers to One Agent Loop - resources

You need Python with uv, Node.js (for the filesystem server, which runs with npx), and a free Gemini API key in a .env file.

## Files for this lecture
- `two_server_agent.py`: the script from the video. It connects to the Research Notes server and the official filesystem server, loads the tools from both, gives each tool a prefix (notes_ or files_), turns them into Gemini functions, and runs one agent loop that sends each call back to the right server.
- `test_two_server_agent.py`: checks the agent without watching the screen (`uv run test_two_server_agent.py`). It needs your Gemini key. It puts notes/files.md back the way it was.
- `two-server-commands.txt`: every command from this lecture, ready to copy.
- `two-server-errors.txt`: the common problems, what they look like, and how to fix them.
- `connect-many-servers-to-one-agent-loop-Resource-Guide.pdf`: the step-by-step guide.
- `.env.example`: copy it to .env and put your Gemini key in place of the placeholder.
- `notes_server.py`: the Research Notes server. `sort-me/`: the folder the filesystem server may use.

Quick start (Windows PowerShell, in this folder):
```
uv sync
uv run two_server_agent.py
```
You should see: the tools loaded from both servers, each with its prefix; Gemini asks for files_list_directory, sent to the files server; Gemini asks for notes_save_note, sent to the notes server; and a short final answer.
On a Mac, the same lines work in Terminal.

## Files from earlier lectures
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from the previous lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `structured-results-clean-errors-and-your-server-in-claude-starter.zip`: the starter files from the previous lecture.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.