"""Supervisor: after every step, the supervisor picks the next specialist, or decides the job is done.

Run in the project folder:
  uv run supervisor.py          (a researcher and a writer)
  uv run supervisor.py --team   (the researcher is a research sub-team with its own supervisor)
Free tier: one run makes about 8 to 12 calls. Wait a minute between runs.
"""
import asyncio
import sys
from typing import Literal

from google.genai import types
from mcp import Client
from pydantic import BaseModel, Field

from lead import MODEL, NOTES, READ_NOTES, gemini, use_tool

TASK = "Write a short Monday briefing: what the team did in November, and what my notes say about coffee."
MAX_STEPS = 6


class Decision(BaseModel):
    next: Literal["researcher", "writer", "done"] = Field(description="Who works next, or done.")
    instruction: str = Field(description="What that specialist should do now.")
    reason: str = Field(description="Why, in ten words or fewer.")


async def decide(boss, team, task, history):
    """The supervisor reads everything so far and picks the next step (structured output)."""
    done_so_far = "\n".join(f"- {who}: {out}" for who, out in history) or "- nothing yet"
    prompt = (f"You are {boss}. Your specialists: {team}.\nTask: {task}\nWork so far:\n{done_so_far}\n"
              "Pick who works next. If the findings miss part of the task, send the researcher again. "
              "Pick done only when the writer's briefing covers the whole task.")
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=Decision)
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt, config=config)
    return reply.parsed


async def specialist(role, job, tool_names):
    """One specialist: its own prompt, only its own tools, one job."""
    async with Client(NOTES) as notes:
        mcp_tools = [t for t in (await notes.list_tools()).tools if t.name in tool_names]
        tools = [types.FunctionDeclaration(name=t.name, description=t.description,
                                           parameters_json_schema=t.input_schema) for t in mcp_tools]
        if "read_notes" in tool_names:
            tools.append(READ_NOTES)
        topics = (await notes.read_resource("notes://list")).contents[0].text.split()
        config = types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=tools)] if tools else None,
            system_instruction=f"You are the {role}. Today is 2026-12-05. Saved note topics: {', '.join(topics)}. "
                               "For search_notes, always pass start and end dates. Do only this job. Use only facts from the notes or the findings you are given, and add nothing else. "
                               "Answer in one or two short plain-text lines, no markdown.")
        contents = [types.Content(role="user", parts=[types.Part(text=job)])]
        for _ in range(4):
            reply = await gemini.aio.models.generate_content(model=MODEL, contents=contents, config=config)
            if not reply.function_calls:
                return (reply.text or "").strip()
            contents.append(reply.candidates[0].content)
            for call in reply.function_calls:
                args = ", ".join(f"{k}={v}" for k, v in call.args.items())
                print(f"      {role} uses {call.name}({args})")
                try:
                    text = await use_tool(notes, call)
                except Exception as error:            # for example, search_notes without dates
                    text = f"Tool error: {error}"
                contents.append(types.Content(role="user", parts=[
                    types.Part.from_function_response(name=call.name, response={"result": text})]))
        return "(no answer after 4 tries)"


async def researcher(job):
    return await specialist("researcher", job, {"search_notes", "read_notes"})


async def writer(job, findings=""):
    return await specialist("writer", f"{job}\nFindings:\n{findings}", set())


class SubDecision(BaseModel):
    next: Literal["meetings searcher", "notes reader", "done"] = Field(description="Who works next, or done.")
    instruction: str = Field(description="What that specialist should do now.")
    reason: str = Field(description="Why, in ten words or fewer.")


async def research_team(job):
    """A research sub-team: its own supervisor, two specialists, and the same loop. It returns one report."""
    history = []
    for step in range(1, 5):
        prompt = (f"You lead a research sub-team. Specialists: meetings searcher (dated meeting notes), "
                  f"notes reader (all notes for one topic).\nJob: {job}\nWork so far:\n"
                  + ("\n".join(f"- {w}: {o}" for w, o in history) or "- nothing yet")
                  + "\nPick who works next, or done when the job is covered.")
        config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=SubDecision)
        d = (await gemini.aio.models.generate_content(model=MODEL, contents=prompt, config=config)).parsed
        print(f"    Research lead, step {step}: {d.next} - {d.reason}")
        if d.next == "done":
            break
        tools = {"search_notes"} if d.next == "meetings searcher" else {"read_notes"}
        history.append((d.next, await specialist(d.next, d.instruction, tools)))
    return "\n".join(out for _, out in history) or "(no findings)"


async def supervise(task, nested=False):
    team = {"researcher": research_team if nested else researcher}
    history = []
    for step in range(1, MAX_STEPS + 1):
        d = await decide("the supervisor", "researcher (reads your notes), writer (writes from findings)", task, history)
        print(f"Step {step}: supervisor picks {d.next} - {d.reason}")
        if d.next == "done":
            break
        if d.next == "writer":
            out = await writer(d.instruction, "\n".join(o for w, o in history if w == "researcher"))
        else:
            out = await team[d.next](d.instruction)
        name = "research team" if nested and d.next == "researcher" else d.next
        print(f"  {name}: {out}\n")
        history.append((d.next, out))
    else:
        print(f"Stopped at the step limit ({MAX_STEPS}).")
    writing = [out for who, out in history if who == "writer"]
    return writing[-1] if writing else "(nothing written)"


if __name__ == "__main__":
    nested = "--team" in sys.argv
    print("Task:", TASK, "\n")
    print("\nBriefing:\n" + asyncio.run(supervise(TASK, nested)))
