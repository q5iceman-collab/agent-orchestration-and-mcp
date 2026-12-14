"""Plan angles, dispatch researchers, request review, approve publication."""
import asyncio

from google.genai import types
from pydantic import BaseModel, Field

from agents.researcher import research
from agents.toolbox import MODEL, Toolbox, ask
from agents.writer import write

ANGLES = 2   # two researchers run the same module with separate tasks


class Plan(BaseModel):
    angles: list[str] = Field(description="Distinct research angles, one short line each.")


async def plan_angles(topic):
    """The editor splits the topic into angles (structured output)."""
    prompt = f"You are a newsroom editor. Plan exactly {ANGLES} distinct research angles for: {topic}"
    config = types.GenerateContentConfig(response_mime_type="application/json",
                                         response_schema=Plan)
    reply = await ask(prompt, config)
    return reply.parsed.angles[:ANGLES]


async def run(topic, draft_id):
    """Plan, research in parallel, hand the findings to the writer, read back the draft."""
    angles = await plan_angles(topic)
    print("Editor's angles:")
    for n, angle in enumerate(angles, 1):
        print(f"  {n}. {angle}")
    results = await asyncio.gather(*(research(n, topic, a) for n, a in enumerate(angles, 1)))
    findings = [note for notes in results for note in notes]
    if not findings:
        raise RuntimeError("No findings were saved, so there is nothing to draft")
    await write(topic, findings, draft_id)
    async with Toolbox("editor") as box:
        failed, text = await box.call("read_draft", {"draft_id": draft_id})
    if failed:
        raise RuntimeError(text)
    return text
