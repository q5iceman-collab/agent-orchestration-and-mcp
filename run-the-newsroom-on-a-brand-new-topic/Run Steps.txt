NEWSROOM: RUN IT ON A BRAND-NEW TOPIC

What this adds: give the team any topic on the command line. The editor, researchers,
writer and A2A fact-checker run as before, the eval set scores the draft, and then the
editor publishes the finished, cited briefing to outputs/<your-topic>.md with the
publishing server. Open the Trace link to follow the run in Jaeger.

CHANGED FILES
  run_newsroom.py   takes a topic, publishes the reviewed briefing (editor.publish span),
                    prints "Published: outputs/<your-topic>.md"
  test_team.py      also checks that the editor can publish

YOU NEED: Python 3.11, Docker Desktop (free) for Jaeger, your Gemini key in .env.

WINDOWS (in this order)
  1. Double-click Setup Team.cmd (installs the locks, runs test_team.py).
  2. Copy .env.example to .env and put your Gemini key in it.
  3. Double-click Start Jaeger.cmd. Open http://localhost:16686
  4. Double-click Start Fact-Checker.cmd. Leave that window open.
  5. In a second window, inside the newsroom folder:
       .venv\Scripts\python.exe run_newsroom.py "How do honeybees choose a new home?"
     (or double-click Run Newsroom.cmd and type your topic)

MACOS AND LINUX (terminal, inside the newsroom folder)
  python3.11 -m venv .venv
  .venv/bin/python -m pip install -r requirements-lock.txt
  .venv/bin/python test_team.py
  cp .env.example .env        (then add your key)
  docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:2.23.0
  .venv/bin/python -m agents.fact_checker      (terminal 1, leave it running)
  .venv/bin/python run_newsroom.py "How do honeybees choose a new home?"   (terminal 2)

EXPECTED OUTPUT (wording changes every run, about 60 to 90 s)
  test_team.py:  The editor can publish the briefing.
                 All role, fact-check and eval checks passed.
  run_newsroom.py "How do honeybees choose a new home?":
    Topic: How do honeybees choose a new home?
    Editor's angles: 1. ... 2. ...
    Researcher 1 starts ... Researcher 2 starts ... done: 2 notes saved
    Writer starts with 4 findings
    Fact-checker, round 1: 5 sections checked, 0 weak
    Reviewed draft 'first-draft' ...  (the briefing with [1] markers and a Sources list)
    Eval: code checks C1=pass C2=pass C3=pass C4=pass C5=pass
          judge J1=2/2 ... J2=2/2 ... J3=2/2 ...
    Score: 11/11  (or close)
    Trace: http://localhost:16686/trace/<trace ID>
    Published: outputs/how-do-honeybees-choose-a-new-home.md
  In the trace, look for: the order (editor.plan, both researchers side by side,
  writer.draft, review rounds, eval.score, editor.publish), the longest bars (the model
  calls) and any step marked red (an error).
  Open the .md file in outputs: every claim has a number, every number has a source.

NEXT STEPS (ideas)
  More angles: ask plan_angles for three angles, so three researchers run.
  More sources: add another free search source as a new MCP server for the researchers.
  Stricter evals: add your own checks to evals/briefing_eval.json and compare scores.

IF SOMETHING GOES WRONG
  "Cannot connect to host 127.0.0.1:8741": start the fact-checker first (step 4).
  No trace in Jaeger: check that the jaeger container is running (docker ps).
  429 or 503: the free tier is busy. The code waits and retries; if it still stops, wait a minute.
  "used its whole step budget" or no draft: run again.
  "Not published: Output already exists with different content": use a new topic, or
    delete the old file in outputs.

Versions: MCP 2.3.0, mcp-server-fetch 2026.12.5, google-genai 3.6.1, google-adk 2.16.1,
a2a-sdk 1.4.1, OpenTelemetry 1.45.2, Jaeger 2.23.0. Model gemini-3.5-flash-lite.
No .env, key, database or installed packages are included.
