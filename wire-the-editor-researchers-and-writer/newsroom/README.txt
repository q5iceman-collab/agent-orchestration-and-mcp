NEWSROOM TEAM: EDITOR, RESEARCHERS AND WRITER

What this adds: the editor plans two angles, two researchers work on them at the same time
with the search, fetch and notes servers, and the writer turns their notes into a cited
Markdown draft saved in the workspace (draft ID: first-draft). Nothing is published yet.

NEW AND CHANGED FILES
  agents/toolbox.py     gives each role only the servers config.json grants it, runs the tool loop
  agents/editor.py      plans angles, runs researchers in parallel, hands findings to the writer
  agents/researcher.py  searches and saves attributed notes
  agents/writer.py      drafts from the notes and saves the draft with save_draft
  run_newsroom.py       runs the team and prints the draft
  test_team.py          role checks, no key needed
  requirements*.txt     now include google-genai 3.6.1 and python-dotenv 1.2.4

WINDOWS
  1. Extract the ZIP (or copy these files into your newsroom folder; keep your config and workspace).
  2. Double-click Setup Team.cmd (Python 3.11 needed). It installs the locks and runs test_team.py.
  3. Copy .env.example to .env and put your Gemini key in it.
  4. Double-click Run Newsroom.cmd  (or: .venv\Scripts\python.exe run_newsroom.py)

MACOS AND LINUX (terminal, inside the newsroom folder)
  python3.11 -m venv .venv
  .venv/bin/python -m pip install -r requirements-lock.txt
  .venv/bin/python test_team.py
  cp .env.example .env        (then add your key)
  .venv/bin/python run_newsroom.py
  Your own topic: .venv/bin/python run_newsroom.py "How do solar batteries work?"

EXPECTED OUTPUT (wording changes every run)
  Topic: How do MCP tools support a research team?
  Editor's angles:
    1. ...
    2. ...
  Researcher 1 starts: ...
  Researcher 2 starts: ...
    Researcher 2 -> search_wikipedia(...)
    Researcher 1 -> search_arxiv(...)
    Researcher 1 -> save_note(...)
  Researcher 1 done: 2 notes saved
  Researcher 2 done: 2 notes saved
  Writer starts with 4 findings
    Writer -> save_draft(draft_id='first-draft', ...)
  Draft 'first-draft' in the workspace (4 linked notes, about 60 s):
  # ... a short briefing with [1] [2] markers and a ## Sources list
  test_team.py prints: All role checks passed.

IF SOMETHING GOES WRONG
  429 or 503: the free tier is busy. The code waits and retries; if it still stops, wait a minute.
  "Tool 'fetch' failed": the researcher gets the error and carries on with search results.
  "used its whole step budget": the model kept calling tools; run again (budget is in config.json).
  "The writer did not save a draft": run again; the draft needs valid note IDs.

Versions: MCP 2.3.0 (MCPServer, Client), mcp-server-fetch 2026.12.5, google-genai 3.6.1,
model gemini-3.5-flash-lite. No .env, key, database or installed packages are included.
