"""Orchestrator-workers: a lead plans the subtasks while it runs, and workers use your notes MCP server.

Run in the project folder:
  uv run lead.py                              (the sample question)
  uv run lead.py "What do my notes say about tea?"
Free tier: each run makes about 2 calls, plus 2 per subtask. If you see 429, wait a minute.
"""
import asyncio
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import Client, StdioServerParameters
from pydantic import BaseModel, Field

load_dotenv()
gemini = genai.Client()
MODEL = "gemini-3.5-flash-lite"
NOTES = StdioServerParameters(command="uv", args=["run", "notes_server.py"])
QUESTION = "Brief me for Monday: what did the team do in November, and what do my notes say about coffee?"


class Subtask(BaseModel):
    topic: str = Field(description="One saved note topic, spelled exactly as listed.")
    task: str = Field(description="One small job for one worker, about that topic.")


class Plan(BaseModel):
    subtasks: list[Subtask] = Field(description="Only the subtasks this question needs.")


async def plan(question, topics):
    """The lead reads the question and decides the subtasks at run time (structured output)."""
    prompt = (f"You lead a small research team. Saved note topics: {topics}.\n"
              f"Split this question into only the subtasks it needs, one topic each:\n{question}")
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=Plan)
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt, config=config)
    return [f"{s.task} (topic: {s.topic})" for s in reply.parsed.subtasks]


READ_NOTES = types.FunctionDeclaration(       # the notes://{topic} resource, offered as a tool
    name="read_notes", description="Read all saved notes for one topic.",
    parameters_json_schema={"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]})


async def use_tool(notes, call):
    if call.name == "read_notes":
        return (await notes.read_resource(f"notes://{call.args['topic']}")).contents[0].text
    result = await notes.call_tool(call.name, dict(call.args))
    return "\n".join(part.text for part in result.content if getattr(part, "text", None))


async def worker(n, task):
    """One worker: its own connection to the notes server, its own tools, one subtask."""
    async with Client(NOTES) as notes:
        mcp_tools = [t for t in (await notes.list_tools()).tools if t.name == "search_notes"]
        tools = [types.FunctionDeclaration(name=t.name, description=t.description,
                                           parameters_json_schema=t.input_schema) for t in mcp_tools]
        config = types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=tools + [READ_NOTES])],
            system_instruction="You are a worker. Today is 2026-12-05. Use one tool to get the notes, "
                               "then answer in one short sentence.")
        contents = [types.Content(role="user", parts=[types.Part(text=task)])]
        for _ in range(3):
            reply = await gemini.aio.models.generate_content(model=MODEL, contents=contents, config=config)
            if not reply.function_calls:
                return (reply.text or "").strip()
            contents.append(reply.candidates[0].content)
            for call in reply.function_calls:
                args = ", ".join(f"{k}={v}" for k, v in call.args.items())
                print(f"  Worker {n} uses {call.name}({args})")
                text = await use_tool(notes, call)
                contents.append(types.Content(role="user", parts=[
                    types.Part.from_function_response(name=call.name, response={"result": text})]))
        return "(no answer after 3 tries)"


async def combine(question, answers):
    """The lead combines the workers' answers into one reply."""
    found = "\n".join(f"- {a}" for a in answers)
    prompt = f"Question: {question}\nWorker answers:\n{found}\nWrite the briefing in two or three short plain-text lines, no markdown."
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt)
    return reply.text.strip()


async def main(question):
    async with Client(NOTES) as notes:
        topics = (await notes.read_resource("notes://list")).contents[0].text.split()
    print("Question:", question)
    subtasks = await plan(question, ", ".join(topics))
    count = f"{len(subtasks)} subtask" + ("" if len(subtasks) == 1 else "s")
    print(f"\nLead's plan, decided at run time ({count}):")
    for n, task in enumerate(subtasks, 1):
        print(f"  {n}. {task}")
    print()
    answers = await asyncio.gather(*(worker(n, task) for n, task in enumerate(subtasks, 1)))
    print("\nWorker answers:")
    for n, answer in enumerate(answers, 1):
        print(f"  {n}. {answer}")
    print("\nBriefing:\n" + await combine(question, answers))


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or QUESTION))
