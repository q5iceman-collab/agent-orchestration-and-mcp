# The Same Server in VS Code with Copilot Free - resources

Everything here is free. No API key is needed for this lecture.

## Files for this lecture
- `make-test-folder.ps1` (Windows) or `make-test-folder.sh` (Mac): makes the test folder `C:\mcp-demo\sort-me` (Mac: `~/mcp-demo/sort-me`) from the sample files in `sort-me/`.
- `mcp-vscode-windows.json` and `mcp-vscode-mac.json`: the config for `.vscode/mcp.json` in your project. It uses `servers` and a `type` field. On a Mac, change `YOURNAME` to your user name.
- `mcp-root-windows.json` and `mcp-root-mac.json`: the same server in the other shape, with `mcpServers`. Same as Claude Desktop and Cursor. Newer VS Code versions read it from a file named `.mcp.json` in the project root.
- `mcp-vscode-broken-path.json`: the VS Code config with one wrong letter, to practice fixing a path.
- `make_config.py`: prints a ready config for any folder, in either format. `python make_config.py C:\some\folder --format vscode` (or `--format mcpservers`)
- `check_config.py`: checks that a config file is valid JSON, tells you which format it uses, and checks that the folders in it exist. `python check_config.py path\to\mcp.json`
- `vscode-locations.txt`: where the files live, and the commands to know.
- `sort-me/`: the sample files (text, markdown, csv, a tiny pdf, two tiny images).

## Files from earlier lectures
`claude_desktop_config-*.json` and `claude-desktop-locations.txt` (the Claude Desktop version of this server), plus the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, the curl files, `pyproject.toml` and `uv.lock`. Run it with `uv run`. `.env.example` is only a pattern: copy it to `.env` yourself if you need it, and never share your `.env`.
