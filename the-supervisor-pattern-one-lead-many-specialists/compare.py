"""One agent or a team? Run one question both ways and compare tokens, time and answer quality.

Run in the project folder:
  uv run compare.py                    (the sample question)
  uv run compare.py "What do my notes say about tea?"
Free tier: one run makes about 8 model calls. If you see 429, wait a minute.
"""
import asyncio
import sys
import time

from google.genai import types
from mcp import Client

import lead
from lead import NOTES, READ_NOTES, MODEL, use_tool

QUESTION = lead.QUESTION
FACTS = ["kick", "python", "agent loop", "cold brew", "espresso"]   # what a good answer must mention

# A meter on every model call: add up the tokens each reply reports.
meter = {"calls": 0, "tokens": 0}
ask_model = lead.gemini.aio.models.generate_content


async def counted(**request):
    reply = await ask_model(**request)
    usage = reply.usage_metadata
    meter["calls"] += 1
    meter["tokens"] += usage.total_token_count
    return reply

lead.gemini.aio.models.generate_content = counted


async def one_agent(question):
    """One agent, one connection, the same tools as the workers, one loop."""
    async with Client(NOTES) as notes:
        mcp_tools = [t for t in (await notes.list_tools()).tools if t.name == "search_notes"]
        tools = [types.FunctionDeclaration(name=t.name, description=t.description,
                                           parameters_json_schema=t.input_schema) for t in mcp_tools]
        topics = (await notes.read_resource("notes://list")).contents[0].text.split()
        config = types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=tools + [READ_NOTES])],
            system_instruction=f"You are one agent. Today is 2026-12-05. Saved note topics: {', '.join(topics)}. "
                               "Use the tools to get the notes, then write the briefing in two or three "
                               "short plain-text lines, no markdown.")
        contents = [types.Content(role="user", parts=[types.Part(text=question)])]
        for _ in range(6):
            reply = await counted(model=MODEL, contents=contents, config=config)
            if not reply.function_calls:
                return (reply.text or "").strip()
            contents.append(reply.candidates[0].content)
            for call in reply.function_calls:
                args = ", ".join(f"{k}={v}" for k, v in call.args.items())
                print(f"  One agent uses {call.name}({args})")
                text = await use_tool(notes, call)
                contents.append(types.Content(role="user", parts=[
                    types.Part.from_function_response(name=call.name, response={"result": text})]))
        return "(no answer after 6 tries)"


async def team(question):
    """The lead agent from lead.py: plan at run time, workers in parallel, one combine."""
    async with Client(NOTES) as notes:
        topics = (await notes.read_resource("notes://list")).contents[0].text.split()
    subtasks = await lead.plan(question, ", ".join(topics))
    answers = await asyncio.gather(*(lead.worker(n, task) for n, task in enumerate(subtasks, 1)))
    print(f"  The lead agent used {len(subtasks)} workers.")
    return await lead.combine(question, answers)


def facts_found(answer):
    return sum(fact in answer.lower() for fact in FACTS)


async def measure(name, run):
    meter.update(calls=0, tokens=0)
    start = time.perf_counter()
    answer = await run
    seconds = time.perf_counter() - start
    print(f"\n{name} answer:\n{answer}\n")
    return {"calls": meter["calls"], "tokens": meter["tokens"], "seconds": seconds,
            "facts": facts_found(answer)}


async def main(question):
    print("Question:", question, "\n")
    single = await measure("One agent", one_agent(question))
    crew = await measure("Lead + workers", team(question))
    print(f"{'':16}{'One agent':>12}{'Lead + workers':>17}")
    print(f"{'Model calls':16}{single['calls']:>12}{crew['calls']:>17}")
    print(f"{'Tokens':16}{single['tokens']:>12,}{crew['tokens']:>17,}")
    print(f"{'Time (seconds)':16}{single['seconds']:>12.1f}{crew['seconds']:>17.1f}")
    print(f"{'Facts (of 5)':16}{single['facts']:>12}{crew['facts']:>17}")
    print(f"\nThe team used {crew['tokens'] / single['tokens']:.1f} times the tokens of one agent.")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or QUESTION))
