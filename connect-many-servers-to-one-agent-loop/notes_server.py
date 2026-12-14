"""Research Notes: a one-file MCP server with one tool, two resources and two prompts.

This version returns a typed result from save_note, and raises a ToolError
the model can recover from when the topic or the text is empty.

Try it in the Inspector:  npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
"""
from dataclasses import dataclass
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

NOTES_DIR = Path(__file__).parent / "notes"

server = MCPServer("research-notes")


def topic_file(topic: str) -> Path:
    name = "".join(c for c in topic.lower() if c.isalnum()) or "general"
    return NOTES_DIR / f"{name}.md"


def saved_notes(topic: str) -> str:
    file = topic_file(topic)
    if not file.exists():
        return "(no notes saved for this topic yet)"
    return file.read_text(encoding="utf-8").strip()


def note_count(file: Path) -> int:
    if not file.exists():
        return 0
    return sum(1 for line in file.read_text(encoding="utf-8").splitlines() if line.startswith("- "))


@dataclass
class SaveResult:
    """The labeled result of saving a note, with one field for each fact."""

    topic: str
    file: str
    note_count: int
    message: str


@server.tool()
def save_note(topic: str, text: str) -> SaveResult:
    """Save a short research note under a topic, so you can find it later."""
    topic = topic.strip()
    text = text.strip()
    if not topic:
        raise ToolError("Please give a topic for this note, then try save_note again.")
    if not text:
        raise ToolError("Please give the note text, then try save_note again.")
    NOTES_DIR.mkdir(exist_ok=True)
    file = topic_file(topic)
    with file.open("a", encoding="utf-8") as f:
        f.write(f"- {text}\n")
    return SaveResult(
        topic=topic,
        file=f"notes/{file.name}",
        note_count=note_count(file),
        message=f"Saved your note to notes/{file.name}.",
    )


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


@server.prompt(name="summarize-notes")
def summarize_notes(topic: str, length: str = "short") -> str:
    """Summarize the saved notes for one topic, in a short or long summary."""
    return (
        f"Summarize my saved notes about {topic} in a {length} summary.\n"
        "Use only what is in the notes, and keep the key points.\n\n"
        f"Notes:\n{saved_notes(topic)}"
    )


@server.prompt(name="draft-outline")
def draft_outline(topic: str, length: str = "short") -> str:
    """Draft an outline from the saved notes for one topic, short or long."""
    return (
        f"Draft a {length} outline for an article about {topic}.\n"
        "Use only my saved notes below, and give each section a clear heading.\n\n"
        f"Notes:\n{saved_notes(topic)}"
    )


if __name__ == "__main__":
    server.run()
