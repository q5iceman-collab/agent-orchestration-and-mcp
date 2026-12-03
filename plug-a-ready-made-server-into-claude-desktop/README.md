# Plug a Ready-Made Server into Claude Desktop - resources

Everything here is free. No API key is needed for this lecture.

## Files for this lecture
- `make-test-folder.ps1` (Windows) or `make-test-folder.sh` (Mac): makes the test folder `C:\mcp-demo\sort-me` (Mac: `~/mcp-demo/sort-me`) from the sample files in `sort-me/`.
- `claude_desktop_config-windows.json` and `claude_desktop_config-mac.json`: the config to add. On a Mac, change `YOURNAME` to your user name.
- `claude_desktop_config-broken-path.json`: the same config with one wrong letter, to practice fixing a path.
- `make_config.py`: prints a ready config for any folder you pick. `python make_config.py C:\some\folder`
- `check_config.py`: checks that your config file is valid JSON and that the folders in it exist. `python check_config.py path\to\claude_desktop_config.json`
- `claude-desktop-locations.txt`: where the config file and the logs live on Windows and Mac.
- `sort-me/`: the sample files (text, markdown, csv, a tiny pdf, two tiny images).

## Files from earlier lectures
Everything else is the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, the curl files, `pyproject.toml` and `uv.lock`. Run it with `uv run`. `.env.example` is only a pattern: copy it to `.env` yourself if you need it, and never share your `.env`.
