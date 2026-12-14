import asyncio

from mcp import Client, StdioServerParameters

# How to start the server: the same command you use in the terminal.
server = StdioServerParameters(
    command="uv",
    args=["run", "notes_server.py"],
)

async def main():
    async with Client(server) as client:          # connect
        print("Connected to:", client.server_info.name)

        tools = await client.list_tools()         # list the tools
        print("\nTools on this server:")
        for tool in tools.tools:
            print(f"- {tool.name}: {tool.description}")

        result = await client.call_tool(          # call one tool
            "save_note",
            {"topic": "tea", "text": "Black tea is often served with milk."},
        )
        print("\nResult of save_note:")
        for key, value in result.structured_content.items():
            print(f"- {key}: {value}")


asyncio.run(main())
