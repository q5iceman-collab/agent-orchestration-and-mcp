"""The specialist's read-only MCP source. Both dates belong to the same note."""
from mcp.server.fastmcp import FastMCP

server = FastMCP("release_records")
RECORDS = {
    "PILOT-07": {
        "source_id": "PILOT-07",
        "launch_date": "2026-05-14",
        "quote": "Pilot approved May 12, 2026. Pilot launched May 14, 2026.",
    }
}

@server.tool()
def read_release(source_id: str) -> dict:
    """Retrieve one fictional release record by exact source ID."""
    return RECORDS.get(source_id, {"source_id": source_id, "missing": True})

if __name__ == "__main__":
    server.run()
