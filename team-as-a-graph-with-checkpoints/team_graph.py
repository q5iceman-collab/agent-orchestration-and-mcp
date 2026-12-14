import asyncio
import os
import sys
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.mcp import MCPAdapter
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

PROJECT_DIR = Path(__file__).resolve().parent
def find_env_file():
    for parent in (PROJECT_DIR, *PROJECT_DIR.parents):
        direct = parent / ".env"
        if direct.is_file():
            return direct
        nested = direct / ".env"
        if nested.is_file():
            return nested
    return None
ENV_FILE = find_env_file()
if ENV_FILE:
    load_dotenv(ENV_FILE)
MODEL_ID = "gemini-3.5-flash-lite"
DB_PATH = "lecture37-checkpoints.sqlite"
THREAD_ID = "course-briefing-001"
TOPIC = "MCP"
TRACE_PATH = PROJECT_DIR / "run-trace.md"


def as_text(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "\n".join(block.get("text", "") for block in value if isinstance(block, dict) and block.get("text"))
    return str(value)

def log(line: str):
    print(line, flush=True)
    with TRACE_PATH.open("a", encoding="utf-8") as trace:
        trace.write(line + "\n")


class TeamState(TypedDict, total=False):
    topic: str
    route: str
    findings: str
    draft: str
    approved: bool


def build_graph(checkpointer, search_tool):
    model = ChatGoogleGenerativeAI(model=MODEL_ID)

    async def supervisor(state: TeamState):
        log("SUPERVISOR -> researcher")
        return {"topic": state.get("topic", TOPIC), "route": "researcher"}

    async def researcher(state: TeamState):
        result = await search_tool.ainvoke({"topic": state["topic"], "start": "2026-11-01", "end": "2026-11-30"})
        log("RESEARCHER called MCP search_notes")
        findings = as_text(result)
        log("FINDINGS: " + findings.replace("\n", " | "))
        return {"findings": findings}

    async def writer(state: TeamState):
        prompt = (
            "Write a concise two-sentence course team briefing using only these notes. "
            "Do not add facts.\n\n" + state["findings"]
        )
        response = await model.ainvoke(prompt)
        draft = as_text(response.content).strip()
        log("WRITER used Gemini: " + MODEL_ID)
        log("DRAFT: " + draft)
        return {"draft": draft}

    def reviewer(state: TeamState):
        decision = interrupt({"draft": state["draft"], "prompt": "Approve this draft to finish the graph?"})
        approved = bool(decision.get("approved", False))
        log("REVIEWER approved: " + str(approved))
        return {"approved": approved}

    graph = StateGraph(TeamState)
    graph.add_node("supervisor", supervisor)
    graph.add_node("researcher", researcher)
    graph.add_node("writer", writer)
    graph.add_node("reviewer", reviewer)
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", lambda state: state["route"], {"researcher": "researcher"})
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", "reviewer")
    graph.add_conditional_edges("reviewer", lambda state: END if state.get("approved") else "writer", {END: END, "writer": "writer"})
    return graph.compile(checkpointer=checkpointer)


async def main(mode: str):
    if not os.getenv("GEMINI_API_KEY"):
        location = ENV_FILE if ENV_FILE else PROJECT_DIR / ".env"
        raise RuntimeError(f"Set GEMINI_API_KEY in your local .env file at {location} before running the Gemini writer node.")
    if mode == "start":
        TRACE_PATH.write_text("LangGraph live run\nModel: " + MODEL_ID + "\nThread: " + THREAD_ID + "\n\n", encoding="utf-8")
    async with MCPAdapter(PROJECT_DIR / "notes_server.py") as adapter:
        tools = await adapter.list_tools()
        log("MCP tools discovered: " + ", ".join(tool.name for tool in tools))
        search_tool = next(tool for tool in tools if tool.name == "search_notes")
        async with AsyncSqliteSaver.from_conn_string(DB_PATH) as checkpointer:
            graph = build_graph(checkpointer, search_tool)
            config = {"configurable": {"thread_id": THREAD_ID}}
            if mode == "start":
                await graph.ainvoke({"topic": TOPIC}, config)
                log("PAUSED: review interrupt reached; checkpoint saved in " + DB_PATH)
                log("Close this process, then run: uv run python team_graph.py resume")
            elif mode == "resume":
                result = await graph.ainvoke(Command(resume={"approved": True}), config)
                log("RESUMED THREAD: " + THREAD_ID)
                log("FINAL DRAFT: " + result.get("draft", ""))
            else:
                raise SystemExit("Usage: uv run python team_graph.py start|resume")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "start"))



