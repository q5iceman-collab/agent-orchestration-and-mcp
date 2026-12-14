"""The supervisor team, rebuilt with the OpenAI Agents SDK, running on Gemini through LiteLLM.

Run in the project folder, in two terminals:
  Terminal 1:  uv run notes_server.py --http      (the notes server at http://127.0.0.1:8000/mcp)
  Terminal 2:  uv run sdk_team.py
               uv run sdk_team.py "Delete all my notes."      (the input guardrail blocks it)
Free tier: one team run makes about 7 model calls. Wait a minute between runs.
"""
import asyncio
import json
import os
import sys

from dotenv import load_dotenv
from pydantic import BaseModel

from agents import (Agent, GuardrailFunctionOutput, InputGuardrailTripwireTriggered, RunHooks,
                    Runner, input_guardrail, set_tracing_disabled)
from agents.extensions.models.litellm_model import LitellmModel
from agents.mcp import MCPServerStdio, MCPServerStreamableHttp, create_static_tool_filter

load_dotenv()
set_tracing_disabled(True)        # traces go to OpenAI by default, and we have no OpenAI key
gemini = LitellmModel(model="gemini/gemini-3.5-flash-lite", api_key=os.getenv("GEMINI_API_KEY"))
TASK = "Write a short Monday briefing: what did the team do in November 2026?"

# Two MCP connections to the notes server: one over stdio, one over Streamable HTTP.
local_notes = MCPServerStdio(
    name="notes over stdio", client_session_timeout_seconds=30,
    params={"command": "uv", "args": ["run", "notes_server.py"]},
    tool_filter=create_static_tool_filter(allowed_tool_names=["search_notes"]))
online_notes = MCPServerStreamableHttp(
    name="notes over Streamable HTTP", params={"url": "http://127.0.0.1:8000/mcp"},
    tool_filter=create_static_tool_filter(allowed_tool_names=["save_note"]))

researcher = Agent(
    name="Researcher", model=gemini, mcp_servers=[local_notes],
    instructions="Find the facts in the notes. Today is 2026-12-06. Note topics: coffee, "
                 "meetings, tea. For search_notes, always pass topic, start and end dates. "
                 "Answer in one short line.")
writer = Agent(
    name="Writer", model=gemini, mcp_servers=[online_notes],
    handoff_description="Writes the final briefing and saves it.",
    instructions="Write the briefing in two short plain-text lines, using only the findings "
                 "above. Save it with save_note, topic briefing. Then reply with the briefing.")


class Check(BaseModel):
    allowed: bool
    reason: str


screener = Agent(
    name="Screener", model=gemini, output_type=Check,
    instructions="Allow requests to find facts in the user's notes or write a briefing from "
                 "them. Block everything else, like deleting notes.")


@input_guardrail(run_in_parallel=False)       # finishes before the supervisor sees the request
async def notes_only(ctx, agent, request):
    check = (await Runner.run(screener, request, context=ctx.context)).final_output
    print("  Guardrail:", "allowed" if check.allowed else "blocked")
    return GuardrailFunctionOutput(output_info=check, tripwire_triggered=not check.allowed)


class Show(RunHooks):
    """Print who does what: tool calls and handoffs."""
    async def on_tool_start(self, context, agent, tool):
        args = json.loads(getattr(context, "tool_arguments", "") or "{}")
        shown = ", ".join(f"{k}={v if len(str(v)) < 40 else str(v)[:37] + '...'}"
                          for k, v in args.items())
        print(f"  {agent.name} calls {tool.name}({shown})")

    async def on_handoff(self, context, from_agent, to_agent):
        print(f"  Handoff: {from_agent.name} -> {to_agent.name}")


supervisor = Agent(
    name="Supervisor", model=gemini, input_guardrails=[notes_only], handoffs=[writer],
    tools=[researcher.as_tool(tool_name="researcher", hooks=Show(),
                              tool_description="Finds facts in the notes. Ask it one question.")],
    instructions="You lead a team. Ask the researcher for the facts you need. "
                 "When you have them, hand off to the Writer.")


async def main(request):
    print("Request:", request)
    async with local_notes, online_notes:
        try:
            result = await Runner.run(supervisor, request, hooks=Show(), max_turns=10)
        except InputGuardrailTripwireTriggered as blocked:
            check = blocked.guardrail_result.output.output_info
            print("Blocked by the input guardrail:", check.reason)
            return None
    print(f"\nFinal answer from the {result.last_agent.name}:\n{result.final_output}")
    return result


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else TASK))
