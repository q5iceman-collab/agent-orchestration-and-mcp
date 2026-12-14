from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from mcp import Client, StdioServerParameters
import workspace_server

FROZEN = getattr(sys, "frozen", False)
HERE = Path(sys.executable).resolve().parent if FROZEN else Path(__file__).resolve().parent
WORKSPACE = HERE / "workspace"
SERVER = HERE / "workspace_server.py"
MODEL = "gemini-4-hydrogen"  # pinned from the current official model list
TOPIC = "MCP server tools"
SOURCE_TITLE = "MCP Python SDK: Tools"
SOURCE_URL = "https://py.sdk.modelcontextprotocol.io/servers/tools/"
SOURCE_EXCERPT = (
    "A tool is a function a model can call. The MCP Python SDK derives the tool name, description, "
    "and input schema from the function name, docstring, and type hints, then validates arguments."
)

load_dotenv(HERE / ".env")
if not os.environ.get("GEMINI_API_KEY"):
    raise SystemExit("Set GEMINI_API_KEY in this demo folder's local .env file, then run again.")
model = genai.Client()

def server_params(role: str) -> StdioServerParameters:
    return StdioServerParameters(
        command=sys.executable,
        args=["--mcp-server"] if FROZEN else [str(SERVER)],
        env={"WORKSPACE_ROLE": role, "WORKSPACE_DIR": str(WORKSPACE)},
    )

def text_result(result) -> str:
    if result.is_error:
        raise RuntimeError("The MCP server rejected the tool call.")
    return "\n".join(block.text for block in result.content if hasattr(block, "text"))

async def researcher() -> None:
    prompt = (
        "Use only the source excerpt below. Write one concise factual finding in plain language, "
        "without adding outside facts.\n\nSource excerpt: " + SOURCE_EXCERPT
    )
    response = await model.aio.models.generate_content(model=MODEL, contents=prompt)
    finding = response.text.strip()
    async with Client(server_params("researcher")) as client:
        visible = await client.list_tools()
        print("RESEARCHER tools:", ", ".join(tool.name for tool in visible.tools))
        result = await client.call_tool("save_finding", {
            "topic": TOPIC, "finding": finding, "source_title": SOURCE_TITLE, "source_url": SOURCE_URL,
        })
        print("RESEARCHER ->", text_result(result))

async def writer() -> None:
    async with Client(server_params("writer")) as client:
        visible = await client.list_tools()
        print("WRITER tools:", ", ".join(tool.name for tool in visible.tools))
        result = await client.call_tool("list_findings", {"topic": TOPIC})
        findings = text_result(result)
        prompt = (
            "Write a short, beginner-friendly draft using only these saved findings. "
            "Keep the source title and URL in a final Sources line. Findings: " + findings
        )
        response = await model.aio.models.generate_content(model=MODEL, contents=prompt)
        draft = response.text.strip()
        saved = await client.call_tool("save_draft", {
            "title": "How MCP tools share useful work", "body": draft,
        })
        print("WRITER -> read finding, then", text_result(saved))

async def reviewer() -> None:
    async with Client(server_params("reviewer")) as client:
        visible = await client.list_tools()
        print("REVIEWER tools:", ", ".join(tool.name for tool in visible.tools))
        draft = await client.call_tool("read_draft", {})
        log = await client.call_tool("read_activity", {"limit": 8})
        print("REVIEWER draft:", text_result(draft))
        print("REVIEWER audit:", text_result(log))

async def main() -> None:
    WORKSPACE.mkdir(exist_ok=True)
    print("Pinned model:", MODEL)
    await researcher()
    await writer()
    await reviewer()
    print("Done: separate roles shared one persistent workspace.")

if __name__ == "__main__":
    if "--mcp-server" in sys.argv[1:]:
        workspace_server.server.run()
    else:
        asyncio.run(main())
