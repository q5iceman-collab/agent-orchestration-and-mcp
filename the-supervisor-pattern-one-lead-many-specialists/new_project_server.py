"""Research helpers for a new project: no sampling, no roots.

summarize_topic calls Gemini directly, instead of sampling the host's model.
list_folder takes the folder as a tool parameter, instead of asking for roots.
"""
import logging
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

load_dotenv()
logging.disable(logging.INFO)  # keep the terminal quiet
MODEL = "gemini-3.5-flash-lite"
NOTES_DIR = Path(__file__).parent / "notes"

server = MCPServer("research-helpers")


@server.tool()
async def summarize_topic(topic: str) -> str:
    """Summarize the saved notes for one topic in one sentence."""
    file = NOTES_DIR / f"{topic}.md"
    if not file.exists():
        raise ToolError(f"No notes saved for {topic}.")
    prompt = "Summarize these notes in one short sentence:\n" + file.read_text()
    gemini = genai.Client()
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt)
    return reply.text.strip()


@server.tool()
def list_folder(folder: str) -> str:
    """List the files in a folder. The caller passes the folder path."""
    path = Path(folder)
    if not path.is_dir():
        raise ToolError(f"{folder} is not a folder.")
    names = sorted(p.name for p in path.iterdir() if p.is_file())
    lines = [f"{len(names)} files in {folder}:"] + [f"- {n}" for n in names]
    return "\n".join(lines)


if __name__ == "__main__":
    server.run()
