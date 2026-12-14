"""Give one role only the MCP servers config.json grants it, and run its Gemini tool loop."""
import asyncio, json
from contextlib import AsyncExitStack
from functools import cache
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import Client, StdioServerParameters

from agents.tracing import tracer
from connection_config import connections

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
MODEL = CONFIG["model_id"]
BUDGET = CONFIG["budgets"]


@cache
def gemini():
    load_dotenv(ROOT / ".env")
    return genai.Client()


class Toolbox:
    """Opens only this role's servers. Tools from other servers do not exist for it."""

    def __init__(self, role):
        self.role, self.servers = role, CONFIG["roles"][role]["servers"]
        self.saved_notes, self.saved_drafts = [], []

    async def __aenter__(self):
        self.stack, self.owner, self.tools = AsyncExitStack(), {}, []
        specs = connections()["mcpServers"]
        for name in self.servers:
            params = StdioServerParameters(**specs[name])
            client = await self.stack.enter_async_context(Client(params, read_timeout_seconds=45))
            for tool in (await client.list_tools()).tools:
                self.owner[tool.name] = client
                self.tools.append(tool)
        return self

    async def __aexit__(self, *error):
        return await self.stack.aclose()

    async def call(self, name, args):
        if name not in self.owner:
            raise PermissionError(f"The {self.role} has no tool called {name}")
        with tracer().start_as_current_span("mcp.call_tool") as span:
            span.set_attribute("mcp.tool", name)
            span.set_attribute("newsroom.role", self.role)
            reply = await self.owner[name].call_tool(name, args)
            span.set_attribute("mcp.is_error", bool(reply.is_error))
        data = reply.structured_content
        if not reply.is_error and name == "save_note":
            self.saved_notes.append(data)
        if not reply.is_error and name == "save_draft":
            self.saved_drafts.append(data)
        text = json.dumps(data) if data else " ".join(getattr(b, "text", "") for b in reply.content)
        return reply.is_error, text


def short(args):
    return ", ".join(f"{k}={str(v)[:40]!r}" for k, v in args.items())


async def ask(contents, config):
    """One model call. On a free-tier 429 or a busy 503, wait and try again."""
    for wait in (20, 40, 0):
        try:
            with tracer().start_as_current_span("model.generate") as span:
                span.set_attribute("gen_ai.request.model", MODEL)
                reply = await gemini().aio.models.generate_content(
                    model=MODEL, contents=contents, config=config)
                usage = reply.usage_metadata
                if usage:
                    span.set_attribute("gen_ai.usage.input_tokens", usage.prompt_token_count or 0)
                    span.set_attribute("gen_ai.usage.output_tokens", usage.candidates_token_count or 0)
                return reply
        except genai.errors.APIError as error:
            if error.code not in (429, 503) or not wait:
                raise
            await asyncio.sleep(wait)


async def run_agent(box, system, task, label):
    """The tool loop: the model asks for tools, we call them, within the step budget."""
    declarations = [types.FunctionDeclaration(name=t.name, description=t.description,
                                              parameters_json_schema=t.input_schema)
                    for t in box.tools]
    config = types.GenerateContentConfig(
        system_instruction=system, tools=[types.Tool(function_declarations=declarations)],
        max_output_tokens=BUDGET["max_output_tokens_per_call"])
    contents = [types.Content(role="user", parts=[types.Part(text=task)])]
    for _ in range(BUDGET["max_model_steps"]):
        reply = await ask(contents, config)
        if not reply.function_calls:
            return (reply.text or "").strip()
        contents.append(reply.candidates[0].content)
        parts = []
        for call in reply.function_calls:
            print(f"  {label} -> {call.name}({short(call.args)})")
            failed, text = await box.call(call.name, dict(call.args))
            key = "error" if failed else "result"
            parts.append(types.Part.from_function_response(name=call.name,
                                                           response={key: text[:6000]}))
        contents.append(types.Content(role="user", parts=parts))
    raise RuntimeError(f"{label} used its whole step budget")
