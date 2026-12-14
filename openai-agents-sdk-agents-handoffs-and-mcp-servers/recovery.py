"""Context isolation and failure recovery: clean workers, timeouts, retries, a step limit and loop detection.

Run in the project folder:
  uv run recovery.py           (three workers, each with a clean context and only its own tool)
  uv run recovery.py --break   (the meetings worker's tool hangs on purpose; watch the team carry on)
Free tier: one run makes about 7 calls. Wait a minute between runs.
"""
import asyncio
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import Client

from lead import MODEL, NOTES, READ_NOTES, use_tool

load_dotenv()
# The SDK retries model calls on 429 and 5xx errors. Our guards below cover the whole worker.
retry = types.HttpRetryOptions(attempts=3)
gemini = genai.Client(http_options=types.HttpOptions(retry_options=retry))

TIMEOUT = 8        # seconds for one worker attempt
RETRIES = 1        # extra attempts after the first one
MAX_STEPS = 4      # tool rounds per attempt
BROKEN = set()     # workers whose tool hangs on purpose (--break)

WORKERS = {        # each worker: one job, and only the tool it needs
    "meetings worker": ("What did the team do in November 2026?", "search_notes"),
    "coffee worker": ("What do the coffee notes say?", "read_notes"),
    "tea worker": ("What do the tea notes say?", "read_notes"),
}
SYSTEM = ("You are one worker on a team. Today is 2026-12-06. "
          "Saved note topics: coffee, meetings, tea. Use your tool to get the notes, "
          "then answer in one short plain-text sentence. "
          "For search_notes, always pass topic, start and end dates.")


class LoopDetected(Exception):
    pass


async def run_tool(name, notes, call):
    if name in BROKEN:
        await asyncio.sleep(3600)                 # simulated outage: the tool never answers
    return await use_tool(notes, call)


async def attempt(name, job, tool_name, n):
    """One attempt: a clean context, one tool, a step limit and loop detection."""
    async with Client(NOTES) as notes:
        mcp_tools = {t.name: t for t in (await notes.list_tools()).tools}
        tool = READ_NOTES if tool_name == "read_notes" else types.FunctionDeclaration(
            name=tool_name, description=mcp_tools[tool_name].description,
            parameters_json_schema=mcp_tools[tool_name].input_schema)
        config = types.GenerateContentConfig(system_instruction=SYSTEM,
                                             tools=[types.Tool(function_declarations=[tool])])
        contents = [types.Content(role="user", parts=[types.Part(text=job)])]   # clean context
        seen = set()
        for _ in range(MAX_STEPS):
            reply = await gemini.aio.models.generate_content(
                model=MODEL, contents=contents, config=config)
            if not reply.function_calls:
                return (reply.text or "").strip()
            contents.append(reply.candidates[0].content)
            for call in reply.function_calls:
                key = (call.name, str(sorted(call.args.items())))
                if key in seen:
                    raise LoopDetected(f"repeated {call.name} with the same arguments")
                seen.add(key)
                args = ", ".join(f"{k}={v}" for k, v in call.args.items())
                print(f"  {name}, attempt {n}: {call.name}({args})")
                text = await run_tool(name, notes, call)
                contents.append(types.Content(role="user", parts=[
                    types.Part.from_function_response(name=call.name, response={"result": text})]))
        raise RuntimeError(f"hit the step limit ({MAX_STEPS})")


async def guarded(name, job, tool_name):
    """Timeout on every attempt, a retry, and a clear failure instead of a crash."""
    for n in range(1, RETRIES + 2):
        try:
            return "OK", await asyncio.wait_for(attempt(name, job, tool_name, n), TIMEOUT)
        except asyncio.TimeoutError:
            error = f"timed out after {TIMEOUT} s"
        except LoopDetected as e:
            error = f"loop detected: {e}"
        except Exception as e:                     # API error, tool error, step limit
            error = str(e) or type(e).__name__
        if n <= RETRIES:
            print(f"  {name}, attempt {n}: {error}, retrying")
            await asyncio.sleep(2)
        else:
            print(f"  {name}: failed after {n} attempts ({error}). The team carries on.")
            return "FAILED", error


async def main():
    if "--break" in sys.argv:
        BROKEN.add("meetings worker")
    print("Workers (clean context, only their own tool):")
    for name, (job, tool_name) in WORKERS.items():
        print(f"  {name}: tool {tool_name}" + ("   <- broken on purpose" if name in BROKEN else ""))
    print()
    results = await asyncio.gather(*(guarded(name, job, tool) for name, (job, tool) in WORKERS.items()))
    done = {name: r for name, r in zip(WORKERS, results)}
    print("\nResults:")
    for name, (status, text) in done.items():
        print(f"  {name}: {status} - {text}")
    found = "\n".join(f"- {name}: {text}" for name, (status, text) in done.items() if status == "OK")
    missing = ", ".join(name for name, (status, _) in done.items() if status != "OK") or "none"
    prompt = (f"Write a Monday briefing in two or three short plain-text lines from these worker results:\n{found}\n"
              f"Workers that failed: {missing}. If any failed, say plainly which part is missing.")
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt)
    print("\nBriefing:\n" + reply.text.strip())


if __name__ == "__main__":
    asyncio.run(main())
