import os
import sys
from pathlib import Path

from crewai import Agent, Crew, LLM, Process, Task
from crewai_tools import MCPServerAdapter
from mcp import StdioServerParameters
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent
SERVER_PATH = PROJECT_DIR / "notes_server.py"
MODEL_ID = "gemini/gemini-3.5-flash-lite"
THREAD_TOPIC = "MCP"


def load_course_key():
    # Prefer a private key file beside this demo; also support the instructor's
    # existing course-root .env directory, which contains the dotenv file.
    for folder in (PROJECT_DIR, *PROJECT_DIR.parents):
        for key_file in (folder / ".env", folder / ".env" / ".env"):
            if key_file.is_file():
                load_dotenv(key_file)
                return key_file
    return None


def build_crew(mcp_tools):
    llm = LLM(model=MODEL_ID)
    researcher = Agent(
        role="Research specialist",
        goal="Find exact dated facts in the course Notes MCP server.",
        backstory="A careful researcher who reports source facts without adding claims.",
        llm=llm,
        tools=mcp_tools,
        verbose=True,
        allow_delegation=False,
    )
    writer = Agent(
        role="Briefing writer",
        goal="Turn the research result into a concise, source-backed update.",
        backstory="A precise writer who uses only evidence passed in the task context.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
    research_task = Task(
        description=(
            "Use the search_notes tool with topic='{topic}', start='2026-11-01', and end='2026-11-30'. "
            "Return exact dates and source wording from the tool only. Never invent notes."
        ),
        expected_output="A short list of matching dated notes copied accurately from the source.",
    )
    briefing_task = Task(
        description=(
            "Write a two-sentence team briefing about {topic}, using only the research task's notes. "
            "Preserve the dates and do not add claims."
        ),
        expected_output="A concise two-sentence briefing based only on the supplied notes.",
        context=[research_task],
    )
    return Crew(
        agents=[researcher, writer],
        tasks=[research_task, briefing_task],
        process=Process.hierarchical,
        manager_llm=MODEL_ID,
        verbose=True,
    )


if __name__ == "__main__":
    load_course_key()
    if not os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
        raise SystemExit("No Gemini key found. Double-click Setup Gemini Key.bat and save your key locally.")
    print(f"CrewAI live run | model={MODEL_ID} | topic={THREAD_TOPIC}", flush=True)
    server = StdioServerParameters(command=sys.executable, args=[str(SERVER_PATH)])
    with MCPServerAdapter(server) as mcp_tools:
        print("MCP tools connected: " + ", ".join(tool.name for tool in mcp_tools), flush=True)
        result = build_crew(mcp_tools).kickoff(inputs={"topic": THREAD_TOPIC})
    print("\nFINAL CREW BRIEFING\n" + str(result), flush=True)
