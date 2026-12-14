"""Checks for lead.py. The first checks need no key: a stand-in lead model and the real notes server.
The live runs happen only when GEMINI_API_KEY is set (in .env).
Run: uv run test_lead.py"""
import asyncio
import os
import subprocess
import sys
import time
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets lead.py import without a key
import lead  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

expect("the plan schema asks for a list of subtasks", "subtasks" in lead.Plan.model_json_schema()["properties"], True)
plan = lead.Plan.model_validate_json('{"subtasks": [{"topic": "tea", "task": "Read the tea notes."}]}')
expect("a JSON plan turns into Python objects", plan.subtasks[0].topic, "tea")

async def fake_generate(model, contents, config):
    """Stand-in lead: returns a plan with one subtask per topic named in the question."""
    picked = [t for t in ("coffee", "tea", "meetings") if t in contents.split("\n")[-1]]
    return SimpleNamespace(parsed=lead.Plan(subtasks=[lead.Subtask(topic=t, task=f"Read {t}") for t in picked]))

real = lead.gemini.aio.models.generate_content
lead.gemini.aio.models.generate_content = fake_generate
expect("one topic in the question -> 1 subtask", len(asyncio.run(lead.plan("About tea?", "coffee, meetings, tea"))), 1)
expect("three topics -> 3 subtasks", len(asyncio.run(lead.plan("coffee, tea and meetings?", "coffee, meetings, tea"))), 3)
lead.gemini.aio.models.generate_content = real

async def worker_tools():
    async with lead.Client(lead.NOTES) as notes:
        names = [t.name for t in (await notes.list_tools()).tools]
        tea = await lead.use_tool(notes, SimpleNamespace(name="read_notes", args={"topic": "tea"}))
        nov = await lead.use_tool(notes, SimpleNamespace(name="search_notes", args={
            "topic": "meetings", "start": "2026-11-01", "end": "2026-11-30"}))
    return names, tea, nov

names, tea, nov = asyncio.run(worker_tools())
expect("the notes server offers search_notes", "search_notes" in names, True)
expect("read_notes reads the notes://tea resource", "80 degrees" in tea, True)
expect("search_notes with dates finds 3 November meetings", "Found 3 meetings notes" in nov, True)

if live:
    r = subprocess.run([sys.executable, "lead.py"], capture_output=True, text=True)
    expect("live run: the lead plans 2 subtasks and writes a briefing",
           "(2 subtasks)" in r.stdout and "Briefing:" in r.stdout, True)
    print("Waiting 60 s for the free-tier limit (15 requests per minute)...")
    time.sleep(60)
    r = subprocess.run([sys.executable, "lead.py", "What do my notes say about tea?"], capture_output=True, text=True)
    expect("live run: a one-topic question gets 1 subtask", "(1 subtask)" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live runs were skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
