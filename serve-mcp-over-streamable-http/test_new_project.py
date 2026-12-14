"""Check the new-project tools without typing: uv run test_new_project.py

The folder checks need no key. The Gemini check runs only when GEMINI_API_KEY is set (in .env).
"""
import asyncio
import os

from dotenv import load_dotenv
from mcp import Client, StdioServerParameters

load_dotenv()
server = StdioServerParameters(command="uv", args=["run", "new_project_server.py"])


async def main():
    async with Client(server) as client:
        tools = {t.name for t in (await client.list_tools()).tools}
        assert {"summarize_topic", "list_folder"} <= tools, tools

        r = await client.call_tool("list_folder", {"folder": "sort-me"})
        text = r.content[0].text
        assert not r.is_error and text.startswith("7 files in sort-me:"), text
        assert "- recipe.txt" in text, text

        r = await client.call_tool("list_folder", {"folder": "no-such-folder"})
        assert r.is_error and "is not a folder" in r.content[0].text, r

        r = await client.call_tool("summarize_topic", {"topic": "nothing-here"})
        assert r.is_error and "No notes saved" in r.content[0].text, r

        checks = 4
        if os.environ.get("GEMINI_API_KEY"):
            r = await client.call_tool("summarize_topic", {"topic": "meetings"})
            assert not r.is_error and len(r.content[0].text) > 20, r
            checks += 1
            print("Gemini summary:", r.content[0].text)
        else:
            print("SKIP: no GEMINI_API_KEY in .env, so the Gemini call was not tested")
    print(f"PASS: all {checks} new-project checks (folder parameter, errors" + (", Gemini call)" if checks == 5 else ")"))


asyncio.run(main())
