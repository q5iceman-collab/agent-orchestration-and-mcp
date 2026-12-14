# Google ADK with a Local MCP Tool

This runnable example connects a Google ADK agent to a local, read-only Notes MCP server. It pins Google ADK 2.16.0, MCP SDK 1.30.0, and the Gemini model ID `gemini-3.5-flash-lite`.

## Before you start

- Windows 10 or 11, Python 3.11–3.14, and `uv` installed.
- Your own Gemini API key. The instructor's private key is never included in this resource pack.
- Current API pricing and availability depend on the Google account and usage. Check Google's Gemini API pricing before running a live model request.

## Run the live demo

1. Copy `.env.example` to a new file named `.env` in this project folder.
2. Add your own key on the `GEMINI_API_KEY=` line. Keep the file private.
3. Double-click `Run Google ADK Demo.bat`. It installs the pinned dependencies, runs the agent, calls the local MCP server, and opens a browser trace page.
4. Follow the page from the student request to the `search_notes` tool call, its date-range arguments, the three returned records, and the final briefing.
5. Reopen `demo-output\live-adk-events.json` if you want to inspect the raw ADK event objects.

The HTML trace is a compact local view built from actual Google ADK Runner events. It is not Google's Dev UI. The records in `notes_server.py` are fictional teaching data, not claims about a real organization.

## What the code does

- `course_notes_researcher\agent.py` defines the ADK agent, model ID, local stdio connection, and one-tool allowlist.
- `course_notes_researcher\notes_server.py` exposes three dated sample notes through one read-only search tool.
- `run_live_demo.py` runs the agent and renders the returned ADK event trace without saving or printing the API key.
- `pyproject.toml` and `uv.lock` pin the dependencies.
- `Run Google ADK Demo.bat` is the one-click launcher.
- `.env.example` is a placeholder only. Never distribute a real `.env` file.

## Troubleshooting

- If the page does not open, open `demo-output\live-adk-trace.html` after the run completes.
- If the API reports a missing key, confirm your private project `.env` file contains `GEMINI_API_KEY=...`. Do not paste the key into chat, code, or screenshots.
- If dependency setup fails, confirm `uv` and Python 3.11–3.14 are installed, then double-click the batch file again.
