"""Checks for delegate.py. The first checks need no key: a stand-in model and stand-in notes.
The live run happens only when GEMINI_API_KEY is set (in .env).
Run: uv run test_delegate.py"""
import asyncio
import io
import os
import subprocess
import sys
from contextlib import redirect_stdout

from dotenv import load_dotenv
from google.genai import types

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets delegate.py import without a key
import delegate  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

seen = []   # what the notes agent received at the start of each job
def text_of(c):
    return " ".join(p.text or "" for p in c.parts)

async def fake_generate(contents, system, tools):
    """A stand-in model: the front desk delegates notes questions; the notes agent reads notes once."""
    def call(name, args):
        fc = types.FunctionCall(name=name, args=args)
        return delegate.Reply("", [fc], types.Content(role="model", parts=[types.Part(function_call=fc)]))
    answered = any(p.function_response for c in contents for p in c.parts)
    if system == delegate.NOTES_AGENT:
        if not answered:
            seen.append(len(contents))
            return call("read_notes", {"topic": "coffee"})
        name = ", Sam" if any("Sam" in text_of(c) for c in contents) else ""
        return delegate.Reply(f"cold brew{name}", [], None)
    last = text_of(contents[-1])
    if contents[-1].parts[0].function_response and tools[0].name == "ask_notes_agent":
        return delegate.Reply("From your notes: " + contents[-1].parts[0].function_response.response["result"], [], None)
    if "notes" in last:
        return call(tools[0].name, {"question": "What do the notes say about coffee?"} if tools[0].name == "ask_notes_agent" else {})
    return delegate.Reply("Hi", [], None)

async def fake_read(topic):
    return "- Cold brew steeps for about twelve hours."

delegate.generate, delegate.read_notes = fake_generate, fake_read
def run(flow):
    seen.clear(); out = io.StringIO()
    with redirect_stdout(out):
        result = asyncio.run(flow())
    return result, out.getvalue()

result, text = run(delegate.handoff_flow)
expect("handoff: the notes agent receives the whole conversation", seen[0], 3)
expect("handoff: the notes agent answers Sam from then on", (result["holds"], "notes agent: cold brew, Sam" in text), ("notes agent", True))
handoff_saw_name = "cold brew, Sam" in text
result, text = run(delegate.tools_flow)
expect("agents as tools: the notes agent receives only the question", seen[0], 1)
expect("agents as tools: the result comes back and the front desk answers", (result["holds"], "front desk: From your notes" in text), ("front desk", True))
expect("only the handoff specialist knows Sam's name", (handoff_saw_name, "cold brew, Sam" in text), (True, False))

if live:
    r = subprocess.run([sys.executable, "delegate.py", "handoff"], capture_output=True, text=True)
    expect("live run: the front desk hands off and the notes agent answers",
           "calls transfer_to_notes_agent" in r.stdout and "notes agent:" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live run was skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
