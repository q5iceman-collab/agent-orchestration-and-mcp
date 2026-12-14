"""Plan angles, dispatch researchers, request review, approve publication."""
import asyncio

from google.genai import types
from pydantic import BaseModel, Field

from agents.researcher import research
from agents.review import fact_check
from agents.toolbox import BUDGET, MODEL, Toolbox, ask
from agents.tracing import tracer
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
    """Plan, research in parallel, draft, then loop: fact-check and revise weak sections."""
    with tracer().start_as_current_span("editor.plan"):
        angles = await plan_angles(topic)
    print("Editor's angles:")
    for n, angle in enumerate(angles, 1):
        print(f"  {n}. {angle}")
    results = await asyncio.gather(*(research(n, topic, a) for n, a in enumerate(angles, 1)))
    findings = [note for notes in results for note in notes]
    if not findings:
        raise RuntimeError("No findings were saved, so there is nothing to draft")
    with tracer().start_as_current_span("writer.draft"):
        await write(topic, findings, draft_id)
    for round_ in range(1, BUDGET["max_review_rounds"] + 1):
        with tracer().start_as_current_span(f"review.round_{round_}"):
            report = await fact_check(draft_id)
            weak = report["weak_sections"]
            print(f"Fact-checker, round {round_}: {report['checked']} sections checked, {len(weak)} weak")
            for w in weak:
                print(f"  weak: {w['section'][:70]!r}\n        {w['reason'][:90]}")
            if not weak:
                break
            if round_ < BUDGET["max_review_rounds"]:
                await write(topic, findings, draft_id, weak)
            else:
                print(f"Review budget used: {len(weak)} weak section(s) left for the editor")
    async with Toolbox("editor") as box:
        failed, text = await box.call("read_draft", {"draft_id": draft_id})
    if failed:
        raise RuntimeError(text)
    return text, findings
