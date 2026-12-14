# Your Team as a Graph

Start with the illustrated [step-by-step resource guide](team-as-a-graph-resource-guide.pdf). It shows what each launcher does and includes screenshots from the recorded demo.

## Run the lesson demo

1. Install Python 3.11+ and [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Double-click **Setup Gemini Key.bat** and add your own key in Notepad. Keep `.env` private.
3. Double-click **Inspect MCP Tool.bat** to explore `search_notes` in MCP Inspector. This is optional.
4. Double-click **Start Graph Demo.bat**. Wait for the reviewer pause, then close its window.
5. Double-click **Resume Graph Demo.bat** to finish the saved thread.

### macOS and Linux

The `.bat` launchers are for Windows. On macOS and Linux, open a terminal in this folder and run the same steps with these commands:

```bash
cp .env.example .env        # then add your own key after GEMINI_API_KEY=
uv sync
uv run python team_graph.py start
uv run python team_graph.py resume
```

To open MCP Inspector, run `npx -y @modelcontextprotocol/inspector uv run python notes_server.py`.

For source code, open `team_graph.py` and `notes_server.py`. The `pyproject.toml` and `uv.lock` files define the demo environment. Do not remove `lecture37-checkpoints.sqlite` between Start and Resume.

## Included files

- `team_graph.py` — LangGraph workflow, Gemini writer, MCP client, and checkpoint resume.
- `notes_server.py` — local sample MCP server and `search_notes` tool.
- `pyproject.toml`, `uv.lock` — project dependencies and locked versions.
- `Setup Gemini Key.bat`, `Inspect MCP Tool.bat`, `Start Graph Demo.bat`, `Resume Graph Demo.bat` — click-to-run helpers.
- `run-trace.md`, `lecture37-checkpoints.sqlite` — generated run output and local checkpoint.

The demo uses Google Gemini API. Check current [pricing and data terms](https://ai.google.dev/gemini-api/docs/pricing) before use. Never share your API key or commit `.env`.
