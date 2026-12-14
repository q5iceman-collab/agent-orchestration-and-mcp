import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

PROJECT_DIR = Path(__file__).resolve().parent
SERVER_PATH = PROJECT_DIR / "notes_server.py"
MODEL_ID = "gemini-3.5-flash-lite"

# Students: keep your personal key in this project's .env file.
load_dotenv(PROJECT_DIR / '.env')
if not os.getenv('GOOGLE_API_KEY') and os.getenv('GEMINI_API_KEY'):
    os.environ['GOOGLE_API_KEY'] = os.environ['GEMINI_API_KEY']

notes_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=[str(SERVER_PATH)],
        ),
    ),
    tool_filter=["search_notes"],
)

root_agent = LlmAgent(
    model=MODEL_ID,
    name="course_notes_researcher",
    description="Find dated course notes and prepare evidence-based briefings.",
    instruction=(
        "Use search_notes for questions about the sample course notes. "
    "For November 2026 notes, pass start=2026-11-01 and end=2026-11-30 to search_notes. "
        "Report only facts returned by the tool and preserve dates. "
    "When asked for a two-sentence briefing, write exactly two sentences and include every matching note. "
        "If no matching notes are returned, say so. Do not invent details."
    ),
    tools=[notes_toolset],
)

