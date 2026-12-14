"""A tiny example MCP server for a cafe.

It offers one of each thing an MCP server can offer:
  - a tool     (an action; the AI model chooses when to use it)
  - a resource (something to read; the app chooses when to attach it)
  - a prompt   (a ready-made request; you, the user, pick it)

You do not need to understand this code yet. We write our own servers later in the course.
Start it on your own computer (stdio):      uv run cafe_server.py
Start it at a web address (Streamable HTTP): uv run cafe_server.py http
Start a second copy at another port:         uv run cafe_server.py http 8001
"""
import sys

from mcp.server.mcpserver import MCPServer

server = MCPServer("cafe")


@server.tool()
def place_order(drink: str) -> str:
    """Place an order for one drink and get a ticket number."""
    return f"Order placed: one {drink}. Your ticket number is 7."


@server.resource("cafe://menu")
def menu() -> str:
    """Today's menu with prices."""
    return "Coffee 3.00\nTea 2.50\nHot chocolate 3.50"


@server.prompt()
def pick_a_drink(mood: str) -> str:
    """Ask for a drink suggestion that fits your mood."""
    return f"I feel {mood}. Suggest one drink from the cafe menu and say why."


if __name__ == "__main__":
    if "http" in sys.argv[1:]:
        # Streamable HTTP: the server listens at http://127.0.0.1:8000/mcp
        # (a simple mode where every request stands alone; a later lecture explains it)
        args = [a for a in sys.argv[1:] if a != "http"]
        port = int(args[0]) if args else 8000
        server.run(transport="streamable-http", json_response=True, stateless_http=True, port=port)
    else:
        server.run()  # stdio: the app starts the server and talks to it over its input and output
