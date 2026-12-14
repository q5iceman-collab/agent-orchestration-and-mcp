# CrewAI manager and MCP demo

This project rebuilds the course’s researcher-and-writer team with CrewAI. A manager delegates two tasks. The researcher receives one search tool from a local MCP server; the writer receives the research result as context.

## Step-by-step guide

Open [the illustrated student guide](crewai-step-by-step-guide.pdf) for GUI setup steps, code file descriptions, screenshots from the working demo, and troubleshooting.

## What you need

- Windows 10 or 11
- Python 3.11 or newer
- `uv` installed and available on PATH
- A Google Gemini API key saved locally in the course `.env` file

The model ID is pinned in `crew_team.py` as `gemini/gemini-3.5-flash-lite`. The demo loads `GEMINI_API_KEY` or `GOOGLE_API_KEY` from the course `.env` file. It never prints the key.

## Run the demo

1. Open `Run Crew Demo.bat`.
2. On its first run, `uv sync` installs the exact versions in `uv.lock`.
3. CrewAI starts the local Notes MCP server through `MCPServerAdapter` and discovers `search_notes`.
4. The hierarchical manager delegates the research task to the Research specialist.
5. The Research specialist searches the notes. The Writer uses the returned notes as task context.
6. Read the final briefing and the sample-only line-count comparison.

The date-stamped notes are fictional teaching data. They are not claims about an actual organization.

## Files

- `crew_team.py` — agents, roles, task descriptions, manager process, Gemini model, adapter lifecycle, and key loading.
- `notes_server.py` — local stdio MCP server with the `search_notes` tool and fixed sample data.
- `compare_lines.py` — counts nonblank, noncomment lines in this sample and shows the prior lecture counts.
- `pyproject.toml` and `uv.lock` — pinned project dependencies.
- `Run Crew Demo.bat` — installs the locked dependencies, runs the crew, and prints the comparison.
- `Setup Gemini Key.bat` — opens the existing local course key file without displaying or copying its value.

## Security and limits

Keep the course `.env` file private. Never commit it or share its contents. This local MCP server returns fixed teaching notes and has no write tools. The code-line counts compare only the three course sample files; they do not rank the frameworks overall.

