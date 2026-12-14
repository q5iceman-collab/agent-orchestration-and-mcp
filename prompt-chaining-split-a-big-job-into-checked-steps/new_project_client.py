"""Call the two new-project tools: a direct model call, and a folder parameter."""
import asyncio
import textwrap

from mcp import Client, StdioServerParameters

server = StdioServerParameters(
    command="uv",
    args=["run", "new_project_server.py"],
)


async def main():
    async with Client(server) as client:
        print("Protocol version:", client.protocol_version)

        args = {"topic": "meetings"}
        result = await client.call_tool("summarize_topic", args)
        print("\nSummary from Gemini:")
        print(textwrap.fill(result.content[0].text, 48))

        args = {"folder": "sort-me"}
        result = await client.call_tool("list_folder", args)
        print("\n" + result.content[0].text)


asyncio.run(main())
