"""Checks without a Gemini key: role map, draft splitting and the eval's code checks.

Windows:       .venv\Scripts\python.exe test_team.py
macOS/Linux:   .venv/bin/python test_team.py
"""
import asyncio

from agents.fact_checker import split_draft
from agents.toolbox import Toolbox
from evals.score import code_checks

DRAFT = ("# Brief\n\nMCP links tools to apps [1].\n\nServers expose tools [2].\n\n"
         "## Sources\n[1] https://en.wikipedia.org/?curid=1\n[2] https://arxiv.org/abs/1\n")
NOTES = [{"id": "abc123def456", "source_url": "https://en.wikipedia.org/?curid=1"}]


async def main():
    async with Toolbox("researcher") as box:
        assert {"search_wikipedia", "fetch", "save_note"} <= set(box.owner)
        assert "publish_draft" not in box.owner
    async with Toolbox("writer") as box:
        try:
            await box.call("publish_draft", {"draft_id": "x", "output_name": "x"})
            raise AssertionError("the writer must not publish")
        except PermissionError as error:
            print("Refused as expected:", error)
    async with Toolbox("fact_checker") as box:
        assert {"read_draft", "fetch"} <= set(box.owner) and "save_note" not in box.owner
    sections, urls = split_draft(DRAFT)
    assert len(sections) == 2 and urls["2"] == "https://arxiv.org/abs/1"
    assert all(code_checks(DRAFT, NOTES).values())
    assert not code_checks("No citations here.", NOTES)["C1"]
    async with Toolbox("editor") as box:
        assert "publish_draft" in box.owner, "the editor must be able to publish"
    print("The editor can publish the briefing.")
    print("All role, fact-check and eval checks passed.")


if __name__ == "__main__":
    asyncio.run(main())
