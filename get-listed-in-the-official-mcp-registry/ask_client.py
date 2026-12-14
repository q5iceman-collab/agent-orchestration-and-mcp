"""Call two tools that ask the user, and answer in the terminal."""
import asyncio

from mcp import Client, StdioServerParameters
from mcp.types import ElicitRequestURLParams, ElicitResult

server = StdioServerParameters(
    command="uv",
    args=["run", "notes_server.py"],
)


async def ask_user(context, params) -> ElicitResult:
    """The server returned a question. Ask the user, then answer."""
    print("\nInput required. The server asks:")
    print(" ", params.message)
    if isinstance(params, ElicitRequestURLParams):
        print("  Secure page:", params.url)
        ok = input("Open it in your browser? (y/n) ")
        return ElicitResult(action="accept" if ok == "y" else "decline")
    answers = {}
    for name, field in params.requested_schema["properties"].items():
        answers[name] = input(f"  {name}, {field['description']}: ")
    print("Your answers:", answers)
    ok = input("Send them? (y = accept, n = decline, c = cancel) ")
    if ok == "y":
        return ElicitResult(action="accept", content=answers)
    return ElicitResult(action="cancel" if ok == "c" else "decline")


async def main():
    async with Client(server, elicitation_callback=ask_user) as client:
        print("Protocol version:", client.protocol_version)

        args = {"topic": "meetings"}
        result = await client.call_tool("search_notes", args)
        print("\nResult:\n" + result.content[0].text)

        result = await client.call_tool("add_search_key", {})
        print("\nResult:\n" + result.content[0].text)


asyncio.run(main())
