NEWSROOM: FACT-CHECKER LOOP, TRACING AND EVALS

What this adds: after the writer saves the first draft, the editor sends it to the
fact-checker, a separate agent called over A2A. The fact-checker reads the draft and
fetches each cited source with its own MCP tools, then returns the weak sections.
The writer fixes them and the editor checks again, up to 2 rounds (max_review_rounds
in config.json). The whole run is traced in Jaeger, and the eval set scores the draft.

NEW AND CHANGED FILES
  agents/fact_checker.py  the fact-checker agent, served over A2A (ADK to_a2a, port 8741)
  agents/review.py        the editor's A2A call (RemoteA2aAgent)
  agents/tracing.py       OpenTelemetry setup, sends spans to Jaeger on port 4318
  agents/editor.py        the review loop; agents/writer.py can now revise weak sections
  agents/toolbox.py       every model call and MCP tool call is a span
  evals/briefing_eval.json  the eval set: 5 code checks + 3 judge questions
  evals/score.py          scores one draft (code checks + Gemini judge, 0-2 each)
  run_newsroom.py         runs the team, prints the reviewed draft, the score and the trace link
  test_team.py            no-key checks
  requirements*.txt       add google-adk[a2a] 2.16.1, opentelemetry-sdk and
                          opentelemetry-exporter-otlp-proto-http 1.45.2 (ADK needs 1.45.2 or lower)

YOU NEED: Python 3.11, Docker Desktop (free) for Jaeger, your Gemini key in .env.

WINDOWS (in this order)
  1. Double-click Setup Team.cmd (installs the locks, runs test_team.py).
  2. Copy .env.example to .env and put your Gemini key in it.
  3. Double-click Start Jaeger.cmd. Open http://localhost:16686
  4. Double-click Start Fact-Checker.cmd. Leave that window open.
  5. Double-click Run Newsroom.cmd  (or: .venv\Scripts\python.exe run_newsroom.py)

MACOS AND LINUX (terminal, inside the newsroom folder)
  python3.11 -m venv .venv
  .venv/bin/python -m pip install -r requirements-lock.txt
  .venv/bin/python test_team.py
  cp .env.example .env        (then add your key)
  docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:2.23.0
  .venv/bin/python -m agents.fact_checker      (terminal 1, leave it running)
  .venv/bin/python run_newsroom.py             (terminal 2)

EXPECTED OUTPUT (wording changes every run, about 90 s)
  test_team.py:  All role, fact-check and eval checks passed.
  run_newsroom.py:
    Editor's angles ... Researcher 1 starts ... Researcher 2 starts ...
    Writer starts with 4 findings
    Fact-checker, round 1: 3 sections checked, 1 weak
      weak: '...'  <the reason>
    Writer revises 1 weak sections
    Fact-checker, round 2: 2 sections checked, 0 weak
    Reviewed draft 'first-draft' ...
    Eval: code checks C1=pass C2=pass C3=pass C4=pass C5=pass
          judge J1=2/2 ... J2=2/2 ... J3=1/2 ...
    Score: 10/11
    Trace: http://localhost:16686/trace/<trace ID>
  Open the trace link: one timeline with the newsroom and fact-checker services,
  every model.generate span and every MCP tool call, and both review rounds.
  If weak sections are still left after round 2, the run says so (the review budget is used).

IF SOMETHING GOES WRONG
  "Cannot connect to host 127.0.0.1:8741": start the fact-checker first (step 4).
  No trace in Jaeger: check that the jaeger container is running (docker ps).
  429 or 503: the free tier is busy. The code waits and retries; if it still stops, wait a minute.
  "used its whole step budget" or no draft: run again.

Versions: MCP 2.3.0, mcp-server-fetch 2026.12.5, google-genai 3.6.1, google-adk 2.16.1,
a2a-sdk 1.4.1, OpenTelemetry 1.45.2, Jaeger 2.23.0. Model gemini-3.5-flash-lite.
No .env, key, database or installed packages are included.
