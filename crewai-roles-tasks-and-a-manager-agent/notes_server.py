import sys
from mcp.server.fastmcp import FastMCP

server = FastMCP("course-research-notes")
NOTES = [
    "2026-11-02 - The team reviewed a shared MCP tool inventory.",
    "2026-11-12 - The team added MCP permission checks before tool execution.",
    "2026-11-23 - The team added MCP run monitoring and checkpoint recovery.",
]


@server.tool()
def search_notes(topic: str, start: str = "2026-11-01", end: str = "2026-11-30") -> str:
    """Search fixed sample notes by topic and inclusive date range."""
    hits = [line for line in NOTES if start <= line[:10] <= end and topic.lower() in line.lower()]
    print(f"MCP TOOL search_notes topic={topic!r} start={start} end={end} hits={len(hits)}", file=sys.stderr, flush=True)
    return "\n".join(hits) if hits else "No matching notes found."


if __name__ == "__main__":
    server.run()
