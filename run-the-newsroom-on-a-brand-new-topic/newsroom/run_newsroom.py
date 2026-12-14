"""Run the newsroom on any topic: research, draft, A2A fact-check loop, eval score, then the editor publishes.

Before you run it: start Jaeger (Docker) and the fact-checker (see Run Steps.txt).
Windows:       .venv\Scripts\python.exe run_newsroom.py
macOS/Linux:   .venv/bin/python run_newsroom.py
New topic:     .venv/bin/python run_newsroom.py "Your topic here"
Needs GEMINI_API_KEY in .env (see .env.example). Free tier: about 15 to 25 model calls per run.
"""
import asyncio, json, re, sys, time

from agents import tracing
from agents.editor import run
from agents.toolbox import CONFIG, ROOT, Toolbox
from evals.score import score

DRAFT_ID = "first-draft"


async def main(topic):
    tracing.setup("newsroom")
    print("Topic:", topic)
    start = time.perf_counter()
    with tracing.tracer().start_as_current_span("newsroom.run") as root:
        text, findings = await run(topic, DRAFT_ID)
        draft = json.loads(text)
        with tracing.tracer().start_as_current_span("eval.score"):
            checks, marks, total, best = await score(topic, draft["markdown"], findings)
        with tracing.tracer().start_as_current_span("editor.publish"):
            name = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60]
            async with Toolbox("editor") as box:
                failed, receipt = await box.call("publish_draft", {"draft_id": draft["id"], "output_name": name})
        trace_id = format(root.get_span_context().trace_id, "032x")
    tracing.flush()
    print(f"\nReviewed draft '{draft['id']}' ({time.perf_counter() - start:.0f} s):\n")
    print(draft["markdown"])
    print("Eval: code checks", " ".join(f"{k}={'pass' if v else 'FAIL'}" for k, v in checks.items()))
    for m in marks:
        print(f"      judge {m.id}={m.score}/2  {m.reason[:80]}")
    print(f"Score: {total}/{best}")
    print(f"Trace: http://localhost:16686/trace/{trace_id}")
    if failed:
        print("Not published:", receipt)
        return
    print("Published:", json.loads(receipt)["file"])
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    config["stage"] = "published briefing"
    config["checkpoints"][3]["status"] = "passed"
    if topic != CONFIG["topic"]:
        config["checkpoints"][4]["status"] = "passed"
    (ROOT / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or CONFIG["topic"]))
