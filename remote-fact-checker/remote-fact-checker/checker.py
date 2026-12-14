"""ADK specialist, served over A2A. Only this process starts the MCP tool."""
import json
import sys
from pathlib import Path

from google.adk.agents import BaseAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.events import Event
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HOST = "127.0.0.1"
PORT = 8741

async def read_source(source_id):
    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("evidence_server.py"))])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as client:
            await client.initialize()
            reply = await client.call_tool("read_release", {"source_id": source_id})
            if reply.isError:
                raise RuntimeError("The source tool could not read the release record.")
            return json.loads(reply.content[0].text)

class FactChecker(BaseAgent):
    async def _run_async_impl(self, ctx):
        from datetime import date
        try:
            request = json.loads(next(part.text for part in ctx.user_content.parts if part.text))
            source_id, claimed = request["source_id"], request["claimed_launch_date"]
            date.fromisoformat(claimed)
            record = await read_source(source_id)
            verdict = "INSUFFICIENT EVIDENCE" if record.get("missing") else (
                "SUPPORTED" if record["launch_date"] == claimed else "CONTRADICTED")
            answer = {"verdict": verdict, "claimed": claimed, "tool": "read_release", **record}
        except (KeyError, ValueError, TypeError, StopIteration):
            answer = {"error": "Supply a source_id and an ISO launch date."}
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(answer))]))

checker = FactChecker(name="release_fact_checker", description="Check a claimed pilot launch date against a release record.")
app = to_a2a(checker, host=HOST, port=PORT)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
