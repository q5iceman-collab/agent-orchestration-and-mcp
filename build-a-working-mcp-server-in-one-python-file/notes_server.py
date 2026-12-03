"""Research Notes: a one-file MCP server with one tool.
Try it in the Inspector:  npx -y @modelcontextprotocol/inspector@2.17.0 uv run notes_server.py
"""
from pathlib import Path

from mcp.server.mcpserver import MCPServer

NOTES_DIR = Path(__file__).parent / "notes"

server = MCPServer("research-notes")


@server.tool()
def save_note(topic: str, text: str) -> str:
    """Save a short research note under a topic, so you can find it later."""
    NOTES_DIR.mkdir(exist_ok=True)
    name = "".join(c for c in topic.lower() if c.isalnum()) or "general"
    file = NOTES_DIR / f"{name}.md"
    with file.open("a", encoding="utf-8") as f:
        f.write(f"- {text}\n")
    return f"Saved your note to notes/{name}.md."


if __name__ == "__main__":
    server.run()
