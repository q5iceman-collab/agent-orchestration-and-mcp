"""Checks for recovery.py. The first checks need no key: a stand-in model, notes server and tools.
The live run happens only when GEMINI_API_KEY is set (in .env).
Run: uv run test_recovery.py"""
import asyncio
import io
import os
import subprocess
import sys
from contextlib import redirect_stdout
from types import SimpleNamespace as NS

from dotenv import load_dotenv
from google.genai import types

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets recovery.py import without a key
import recovery  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

class FakeNotes:                       # stands in for the notes MCP server
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False
    async def list_tools(self):
        return NS(tools=[NS(name="search_notes", description="Find notes", input_schema={"type": "object"})])

seen = []                              # (messages in context, tool names) at each worker's first call
def fake_model(mode):
    """mode: 'answer' = one tool call then an answer, 'loop' = same call forever, 'steps' = new call forever."""
    async def generate_content(model, contents, config=None):
        if config is not None and len(contents) == 1:
            seen.append((len(contents), [f.name for f in config.tools[0].function_declarations]))
        if config is None:
            return NS(text="briefing", function_calls=None, candidates=[])
        calls = sum(1 for c in contents if c.role == "model")
        if mode == "answer" and calls >= 1:
            return NS(text="found it", function_calls=None, candidates=[])
        args = {"topic": "coffee"} if mode != "steps" else {"topic": f"t{calls}"}
        fc = types.FunctionCall(name="read_notes", args=args)
        return NS(text=None, function_calls=[fc],
                  candidates=[NS(content=types.Content(role="model", parts=[types.Part(function_call=fc)]))])
    return NS(aio=NS(models=NS(generate_content=generate_content)))

async def fake_tool(notes, call):
    return "- Cold brew steeps for about twelve hours."

recovery.Client = lambda params: FakeNotes()
recovery.use_tool = fake_tool
recovery.TIMEOUT = 0.5
def run(coro_fn, mode="answer"):
    seen.clear(); recovery.gemini = fake_model(mode); out = io.StringIO()
    async def go():
        real_sleep = asyncio.sleep
        async def short(s): await real_sleep(min(s, 0.6))   # keep the retry pause short in tests
        recovery.asyncio.sleep = short
        try:
            return await coro_fn()
        finally:
            recovery.asyncio.sleep = real_sleep
    with redirect_stdout(out):
        result = asyncio.run(go())
    return result, out.getvalue()

result, text = run(lambda: recovery.guarded("coffee worker", "What do the coffee notes say?", "read_notes"))
expect("each worker starts with a clean context and only its own tool", seen[0], (1, ["read_notes"]))
expect("a healthy worker returns OK", result, ("OK", "found it"))

recovery.BROKEN.add("meetings worker")
result, text = run(lambda: recovery.guarded("meetings worker", "Search the meetings notes.", "read_notes"))
expect("a hung tool times out, is retried, then fails cleanly", (result[0], "timed out" in result[1], text.count("attempt 1")), ("FAILED", True, 2))
result, text = run(lambda: asyncio.gather(recovery.guarded("meetings worker", "x", "read_notes"),
                                          recovery.guarded("coffee worker", "y", "read_notes")))
expect("the team carries on when one worker fails", [r[0] for r in result], ["FAILED", "OK"])
recovery.BROKEN.clear()

result, text = run(lambda: recovery.guarded("tea worker", "z", "read_notes"), mode="loop")
expect("the same call twice is caught as a loop", "loop detected" in result[1], True)
result, text = run(lambda: recovery.guarded("tea worker", "z", "read_notes"), mode="steps")
expect("a worker that never finishes stops at the step limit", "step limit (4)" in result[1], True)

if live:
    r = subprocess.run([sys.executable, "recovery.py"], capture_output=True, text=True)
    expect("live run: three workers answer and the team writes a briefing",
           r.stdout.count(": OK - ") == 3 and "Briefing:" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live run was skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
