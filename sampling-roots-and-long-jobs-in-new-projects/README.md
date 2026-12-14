# Sampling, Roots and Long Jobs in New Projects - resources

You need Python with uv, and a free Gemini API key for the summary tool (the folder tool needs no key).
Copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.

## Files for this lecture
- `new_project_server.py`: a small server for a new project, with no sampling and no roots. `summarize_topic` calls Gemini directly (gemini-3.5-flash-lite, free tier) instead of asking the host's model. `list_folder` takes the folder as a tool parameter instead of asking for roots.
- `new_project_client.py`: the client from the video. It calls both tools. It registers no sampling or roots callbacks, because nothing needs them.
- `test_new_project.py`: checks everything without typing (`uv run test_new_project.py`). The Gemini check runs only when your key is in .env.
- `new-project-commands.txt`: every command from this lecture, and the expected output.
- `new-project-errors.txt`: the common problems, what they look like, and how to fix them.
- `new-project-notes.txt`: old versus new names side by side, and how the Tasks extension works.
- `sampling-roots-and-long-jobs-in-new-projects-Resource-Guide.pdf`: the step-by-step guide.
- `sampling-roots-and-long-jobs-in-new-projects-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder):
```
copy .env.example .env
uv sync
uv run new_project_client.py
```
You should see: Protocol version: 2026-07-28, a one-sentence summary from Gemini of the meetings notes, then "7 files in sort-me:" with the seven file names.
On a Mac, use `cp .env.example .env`; the other lines are the same in Terminal.

## Files from earlier lectures
- `notes_server.py`, `ask_client.py`, `test_elicitation.py`, `notes/meetings.md` and the `elicitation-*.txt` files: the server that asks the user (form mode and URL mode), from the previous lecture.
- `elicitation-let-a-server-ask-the-user-mid-task-starter.zip`: the starter files from the previous lecture.
- `two_server_agent.py`, `test_two_server_agent.py`, `two-server-commands.txt` and `two-server-errors.txt`: one agent loop with two servers, from an earlier lecture. These need a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from an earlier lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
