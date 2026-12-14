Shared workspace demo - run it from the Python source
=====================================================

These are the same two files shown in the lecture:
  workspace_server.py  - the shared-workspace MCP server (role-scoped tools)
  agent_team.py        - the researcher, writer and reviewer clients

Steps (Windows, macOS or Linux, with uv installed as in the setup lecture):
  1. Copy .env.example to .env and put your own Gemini API key after GEMINI_API_KEY=
     Keep .env private. Never upload or share it.
  2. In this folder run:   uv run --project . python agent_team.py
     (on Windows you can double-click Run-Demo.bat instead)
  3. Expected output: the pinned model name, the researcher's saved finding,
     the writer's saved draft and the reviewer's view. Three files appear in
     the workspace folder: findings.json, draft.json and activity.jsonl.
     Compare them with the samples in expected-output (your text will differ,
     because Gemini writes it fresh each run).
  4. Optional - open the server in the MCP Inspector:
       uv run --project . mcp dev workspace_server.py
     (or double-click Run-Inspector.bat), then use the Tools tab and call read_draft.

If the model name in agent_team.py is no longer listed by Google, change MODEL
to a current Gemini model from the official model list and run again.
