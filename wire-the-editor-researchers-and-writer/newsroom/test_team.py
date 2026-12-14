"""Checks without a Gemini key: each role gets only its servers, and a blocked tool is refused.

Windows:       .venv\Scripts\python.exe test_team.py
macOS/Linux:   .venv/bin/python test_team.py
"""
import asyncio

from agents.toolbox import Toolbox


async def main():
    async with Toolbox("researcher") as box:
        assert {"search_wikipedia", "search_arxiv", "fetch", "save_note"} <= set(box.owner)
        assert "publish_draft" not in box.owner
    async with Toolbox("writer") as box:
        assert "save_draft" in box.owner and "search_wikipedia" not in box.owner
        try:
            await box.call("publish_draft", {"draft_id": "x", "output_name": "x"})
            raise AssertionError("the writer must not publish")
        except PermissionError as error:
            print("Refused as expected:", error)
    async with Toolbox("editor") as box:
        assert "publish_draft" in box.owner and "save_note" not in box.owner
    print("All role checks passed.")


if __name__ == "__main__":
    asyncio.run(main())
