"""Checks for supervisor.py. The first checks need no key: a stand-in supervisor and specialists.
The live run happens only when GEMINI_API_KEY is set (in .env).
Run: uv run test_supervisor.py"""
import asyncio
import io
import os
import subprocess
import sys
from contextlib import redirect_stdout

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets supervisor.py import without a key
import supervisor  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

expect("the supervisor can pick researcher, writer or done",
       supervisor.Decision.model_json_schema()["properties"]["next"]["enum"], ["researcher", "writer", "done"])

def run(script, max_steps=6):
    """A stand-in supervisor that follows `script` (a list of picks), and stand-in specialists."""
    picks = iter(script); calls = []
    async def decide(boss, team, task, history):
        calls.append(len(history))
        return supervisor.Decision(next=next(picks, "researcher"), instruction="do it", reason="test")
    async def researcher(job):
        return "found: kickoff"
    async def writer(job, findings=""):
        return f"briefing from [{findings}]"
    old = (supervisor.decide, supervisor.researcher, supervisor.writer, supervisor.MAX_STEPS)
    supervisor.decide, supervisor.researcher, supervisor.writer, supervisor.MAX_STEPS = decide, researcher, writer, max_steps
    out = io.StringIO()
    with redirect_stdout(out):
        result = asyncio.run(supervisor.supervise("task"))
    supervisor.decide, supervisor.researcher, supervisor.writer, supervisor.MAX_STEPS = old
    return result, out.getvalue(), calls

result, text, calls = run(["researcher", "writer", "done"])
expect("the supervisor decides again after every step", calls, [0, 1, 2])
expect("the writer gets the researcher's findings", result, "briefing from [found: kickoff]")
result, text, calls = run(["researcher", "writer", "researcher", "writer", "done"])
expect("it can go back to a specialist (not a fixed plan)", text.count("picks researcher"), 2)
result, text, calls = run([], max_steps=3)
expect("a supervisor that never says done stops at the step limit", "step limit (3)" in text and len(calls) == 3, True)

if live:
    r = subprocess.run([sys.executable, "supervisor.py"], capture_output=True, text=True)
    expect("live run: the supervisor picks steps and finishes with a briefing",
           "Step 1: supervisor picks" in r.stdout and "Briefing:" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live run was skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
