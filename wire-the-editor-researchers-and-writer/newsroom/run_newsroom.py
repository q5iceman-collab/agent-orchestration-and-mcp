"""Run the editor, researchers and writer. The first draft is saved in the workspace.

Windows:       .venv\Scripts\python.exe run_newsroom.py
macOS/Linux:   .venv/bin/python run_newsroom.py
Add a topic in quotes to change it. Needs GEMINI_API_KEY in .env (see .env.example).
Free tier: about 8 to 14 model calls per run. If you see 429, wait a minute.
"""
import asyncio, json, sys, time

from agents.editor import run
from agents.toolbox import CONFIG, ROOT

DRAFT_ID = "first-draft"


async def main(topic):
    print("Topic:", topic)
    start = time.perf_counter()
    draft = json.loads(await run(topic, DRAFT_ID))
    print(f"\nDraft '{draft['id']}' in the workspace "
          f"({len(draft['note_ids'])} linked notes, {time.perf_counter() - start:.0f} s):\n")
    print(draft["markdown"])
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    config["stage"] = "first draft"
    config["checkpoints"][2]["status"] = "passed"
    (ROOT / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main(" ".join(sys.argv[1:]) or CONFIG["topic"]))
