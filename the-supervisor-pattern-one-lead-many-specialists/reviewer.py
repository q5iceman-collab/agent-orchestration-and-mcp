"""Evaluator-optimizer: a writer drafts, a reviewer scores the draft against a checklist and sends notes back.

Run in the project folder:
  uv run reviewer.py              (checklist reviewer: loop until it passes or hits the round limit)
  uv run reviewer.py --general    (the same writer, but each round only says "Make it better.")
Free tier: each run makes up to 7 calls. Wait a minute between runs. If you see 429, wait a minute.
"""
import asyncio
import sys
import textwrap

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import Client, StdioServerParameters
from pydantic import BaseModel, Field

load_dotenv()
gemini = genai.Client()
MODEL = "gemini-3.5-flash-lite"
NOTES = StdioServerParameters(command="uv", args=["run", "notes_server.py"])
TASK = "Write a short update for the team about what we did in November."
MAX_ROUNDS = 3
CHECKLIST = [
    "Names all three November meetings: the kickoff, the Python choice and the agent loop demo.",
    "Is 50 words or fewer.",
    "The last sentence says what the team will do next.",
    "Uses plain words a new team member would understand.",
]


class Check(BaseModel):
    item: str = Field(description="The checklist item, copied exactly.")
    passed: bool
    note: str = Field(description="If it fails: one specific fix. If it passes: an empty string.")


class Review(BaseModel):
    checks: list[Check]


async def write(notes, draft=None, feedback=None):
    """The writer: a first draft from the notes, or a new draft that follows the feedback."""
    prompt = f"{TASK}\nNotes:\n{notes}"
    if draft:
        prompt += f"\n\nYour last draft:\n{draft}\n\nFeedback:\n{feedback}\nWrite a new draft. Fix every note, and keep what already works."
    prompt += "\nReply with the update only, as one plain-text paragraph (no markdown)."
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt)
    return reply.text.strip()


async def review(draft):
    """The reviewer: checks the draft against each checklist item (structured output)."""
    items = "\n".join(f"- {c}" for c in CHECKLIST)
    prompt = (f"You review team updates. Check this draft against every item.\nChecklist:\n{items}\n\n"
              f"Draft ({len(draft.split())} words):\n{draft}")
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=Review)
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=prompt, config=config)
    return reply.parsed.checks


def show(title, draft):
    print(title)
    print(textwrap.fill(draft, 105, initial_indent="  ", subsequent_indent="  "))


def score(checks):
    passed = sum(c.passed for c in checks)
    print(f"Review: {passed}/{len(checks)} checks passed")
    for c in checks:
        if not c.passed:
            print(f"  FAIL {c.item}\n       note: {c.note}")
    return passed == len(checks)


async def checklist_loop(notes):
    draft = await write(notes)
    for rnd in range(1, MAX_ROUNDS + 1):
        show(f"\nRound {rnd} draft ({len(draft.split())} words):", draft)
        checks = await review(draft)
        if score(checks):
            print(f"\nPASS after {rnd} round(s).")
            return
        if rnd == MAX_ROUNDS:
            print(f"\nStopped at the round limit ({MAX_ROUNDS}). Last draft kept, still failing.")
            return
        notes_back = "\n".join(f"- {c.note}" for c in checks if not c.passed)
        draft = await write(notes, draft, notes_back)


async def general_loop(notes):
    draft = await write(notes)
    for rnd in range(1, MAX_ROUNDS):
        draft = await write(notes, draft, "Make it better.")
    show(f'\nAfter {MAX_ROUNDS} rounds of "Make it better." ({len(draft.split())} words):', draft)
    print("\nChecking it once against the same checklist:")
    score(await review(draft))


async def main():
    async with Client(NOTES) as session:
        result = await session.call_tool("search_notes", {"topic": "meetings", "start": "2026-11-01", "end": "2026-11-30"})
        notes = "\n".join(part.text for part in result.content if getattr(part, "text", None))
    print("Task:", TASK)
    print("Checklist:")
    for n, item in enumerate(CHECKLIST, 1):
        print(f"  {n}. {item}")
    await (general_loop(notes) if "--general" in sys.argv else checklist_loop(notes))


if __name__ == "__main__":
    asyncio.run(main())
