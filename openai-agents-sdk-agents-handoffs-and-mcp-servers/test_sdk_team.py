"""Checks for sdk_team.py. The first five need no key; the live runs need GEMINI_API_KEY in .env.
Run in the project folder:  uv run test_sdk_team.py   (it starts the HTTP notes server itself)"""
import asyncio
import os
import subprocess
import sys
import time
from pathlib import Path

from agents import InputGuardrailTripwireTriggered, Runner
from agents.testing import ScriptedModel, UnexpectedModelCall, assistant_message

import sdk_team as team

ok = True


def check(name, good, got):
    global ok
    ok = ok and bool(good)
    print(("PASS" if good else "FAIL") + ":", name, "->", got)


async def offline():
    g = team.notes_only
    check("the supervisor has an input guardrail that runs first",
          team.supervisor.input_guardrails == [g] and g.run_in_parallel is False,
          (g.get_name(), g.run_in_parallel))
    check("researcher uses stdio, writer uses Streamable HTTP",
          (type(team.local_notes).__name__, type(team.online_notes).__name__) ==
          ("MCPServerStdio", "MCPServerStreamableHttp"),
          (team.researcher.mcp_servers[0].name, team.writer.mcp_servers[0].name))
    check("the supervisor hands off to the Writer and calls the researcher as a tool",
          [h.name for h in team.supervisor.handoffs] == ["Writer"]
          and [t.name for t in team.supervisor.tools] == ["researcher"],
          ([h.name for h in team.supervisor.handoffs], [t.name for t in team.supervisor.tools]))
    async with team.local_notes:                 # stdio: starts notes_server.py, no key needed
        tools = await team.researcher.get_mcp_tools(None)
    check("the researcher sees only search_notes", [t.name for t in tools] == ["search_notes"],
          [t.name for t in tools])
    # A stand-in screener says no. The supervisor's model has no steps, so any call would fail.
    real_screener, real_sup = team.screener.model, team.supervisor.model
    team.screener.model = ScriptedModel(
        [[assistant_message('{"allowed": false, "reason": "Deleting notes is not allowed."}')]])
    team.supervisor.model = ScriptedModel([])
    try:
        await Runner.run(team.supervisor, "Delete all my notes.")
        got = "not blocked"
    except InputGuardrailTripwireTriggered as e:
        got = e.guardrail_result.output.output_info.reason
    except UnexpectedModelCall:
        got = "the supervisor ran"
    finally:
        team.screener.model, team.supervisor.model = real_screener, real_sup
    check("the guardrail blocks the request before the supervisor runs",
          got == "Deleting notes is not allowed.", got)


async def live():
    briefing = Path("notes/briefing.md")
    before = briefing.read_text(encoding="utf-8") if briefing.exists() else ""
    server = subprocess.Popen([sys.executable, "notes_server.py", "--http"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(4)
    try:
        result = await team.main(team.TASK)
        after = briefing.read_text(encoding="utf-8") if briefing.exists() else ""
        check("live: the Writer answers and saves the briefing over HTTP",
              result is not None and result.last_agent.name == "Writer"
              and len(after) > len(before),
              result.last_agent.name if result else None)
        await asyncio.sleep(5)
        try:
            await Runner.run(team.supervisor, "Delete all my notes.")
            got = "not blocked"
        except InputGuardrailTripwireTriggered:
            got = "blocked"
        check("live: the guardrail blocks a delete request", got == "blocked", got)
    finally:
        server.terminate()
        if before:
            briefing.write_text(before, encoding="utf-8")
        elif briefing.exists():
            briefing.unlink()             # leave the notes folder as it was


asyncio.run(offline())
if os.getenv("GEMINI_API_KEY"):
    asyncio.run(live())
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live runs were skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
