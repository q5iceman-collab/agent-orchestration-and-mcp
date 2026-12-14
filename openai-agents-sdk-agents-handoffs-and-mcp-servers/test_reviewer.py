"""Checks for reviewer.py. The first checks need no key: a stand-in writer and reviewer.
The live runs happen only when GEMINI_API_KEY is set (in .env).
Run: uv run test_reviewer.py"""
import asyncio
import io
import os
import subprocess
import sys
import time
from contextlib import redirect_stdout
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets reviewer.py import without a key
import reviewer  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

expect("the review schema has a list of checks", "checks" in reviewer.Review.model_json_schema()["properties"], True)
expect("the checklist has 4 specific items", len(reviewer.CHECKLIST), 4)

def stand_in(fail_rounds):
    """A writer that numbers its drafts, and a reviewer that fails the first `fail_rounds` drafts."""
    calls = {"write": 0, "review": 0}
    async def fake(model, contents, config=None):
        if config is None:
            calls["write"] += 1
            return SimpleNamespace(text=f"draft {calls['write']}")
        calls["review"] += 1
        good = calls["review"] > fail_rounds
        checks = [reviewer.Check(item=c, passed=good or i > 0, note="" if good or i > 0 else "Name the demo.")
                  for i, c in enumerate(reviewer.CHECKLIST)]
        return SimpleNamespace(parsed=reviewer.Review(checks=checks))
    return fake, calls

def run(fail_rounds):
    fake, calls = stand_in(fail_rounds)
    reviewer.gemini.aio.models.generate_content = fake
    out = io.StringIO()
    with redirect_stdout(out):
        asyncio.run(reviewer.checklist_loop("notes"))
    return out.getvalue(), calls

real = reviewer.gemini.aio.models.generate_content
text, calls = run(1)
expect("fails once, then passes: stops after round 2", "PASS after 2 round(s)" in text, True)
expect("the failing note is sent back to the writer", "note: Name the demo." in text and calls["write"] == 2, True)
text, calls = run(99)
expect("never passes: stops at the round limit of 3", "round limit (3)" in text and calls["review"] == 3, True)
reviewer.gemini.aio.models.generate_content = real

if live:
    r = subprocess.run([sys.executable, "reviewer.py"], capture_output=True, text=True)
    expect("live checklist run: reviews the drafts and stops (pass or limit)",
           "Review:" in r.stdout and ("PASS after" in r.stdout or "round limit" in r.stdout), True)
    print("Waiting 60 s for the free-tier limit (15 requests per minute)...")
    time.sleep(60)
    r = subprocess.run([sys.executable, "reviewer.py", "--general"], capture_output=True, text=True)
    expect("live general run: scores the final draft once", "Checking it once" in r.stdout and "Review:" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live runs were skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
