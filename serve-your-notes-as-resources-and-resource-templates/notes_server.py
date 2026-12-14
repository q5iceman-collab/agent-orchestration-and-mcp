"""Research Notes: a one-file MCP server with one tool and two resources.
Try it in the Inspector:  npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
"""
from pathlib import Path

from mcp.server.mcpserver import MCPServer

NOTES_DIR = Path(__file__).parent / "notes"

server = MCPServer("research-notes")


def topic_file(topic: str) -> Path:
    name = "".join(c for c in topic.lower() if c.isalnum()) or "general"
    return NOTES_DIR / f"{name}.md"


@server.tool()
def save_note(topic: str, text: str) -> str:
    """Save a short research note under a topic, so you can find it later."""
    NOTES_DIR.mkdir(exist_ok=True)
    with topic_file(topic).open("a", encoding="utf-8") as f:
        f.write(f"- {text}\n")
    return f"Saved your note to notes/{topic_file(topic).name}."


@server.resource("notes://list", description="List every topic that has saved notes.")
def list_notes() -> str:
    files = sorted(NOTES_DIR.glob("*.md")) if NOTES_DIR.exists() else []
    if not files:
        return "No notes saved yet."
    return "\n".join(f.stem for f in files)


@server.resource("notes://{topic}", description="Read the saved notes for one topic.")
def read_notes(topic: str) -> str:
    file = topic_file(topic)
    if not file.exists():
        return f"No notes saved for the topic {topic}."
    return file.read_text(encoding="utf-8")


if __name__ == "__main__":
    server.run()
