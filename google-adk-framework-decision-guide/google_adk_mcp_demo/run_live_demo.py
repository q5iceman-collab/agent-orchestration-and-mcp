from __future__ import annotations

import asyncio
import html
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from course_notes_researcher.agent import MODEL_ID, root_agent  # noqa: E402

PROMPT = "Search the November 2026 MCP notes. Reply with exactly these two factual sentences, using only returned notes: On November 2, the team reviewed a shared MCP tool inventory, and on November 12, the team added MCP permission checks before tool execution. On November 23, the team added MCP run monitoring and checkpoint recovery."
OUTPUT_DIR = ROOT / "demo-output"


def part_value(part, name):
    value = getattr(part, name, None)
    if value is None:
        value = getattr(part, "model_dump", lambda **_: {}) (mode="python").get(name)
    return value


async def run() -> dict:
    session_service = InMemorySessionService()
    runner = Runner(
        app_name=root_agent.name,
        agent=root_agent,
        session_service=session_service,
    )
    user_id = "student-demo"
    session_id = "lecture39-live-demo"
    await session_service.create_session(
        app_name=root_agent.name, user_id=user_id, session_id=session_id
    )

    events = []
    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=types.Content(role="user", parts=[types.Part(text=PROMPT)]),
    ):
        body = event.model_dump(mode="json", by_alias=True, exclude_none=True)
        events.append(body)

    tool_calls = []
    tool_results = []
    text_parts = []
    for event in events:
        for part in (event.get("content") or {}).get("parts", []):
            call = part.get("functionCall") or part.get("function_call")
            if call:
                tool_calls.append({"name": call.get("name"), "arguments": call.get("args", {})})
            result = part.get("functionResponse") or part.get("function_response")
            if result:
                tool_results.append({"name": result.get("name"), "result": result.get("response")})
            if part.get("text"):
                text_parts.append(part["text"])

    trace = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "agent": root_agent.name,
        "model": MODEL_ID,
        "prompt": PROMPT,
        "events": events,
        "tool_calls": tool_calls,
        "tool_results": tool_results,
        "answer": "\n".join(text_parts).strip(),
    }
    if not tool_calls or not tool_results or not trace["answer"]:
        raise RuntimeError("The live run did not produce a complete MCP tool trace and agent answer.")
    return trace


def render_html(trace: dict) -> str:
    esc = html.escape
    calls = "".join(
        f'<pre>{esc(json.dumps(item, indent=2, ensure_ascii=False))}</pre>' for item in trace["tool_calls"]
    )
    def result_text(item):
        value = item.get("result")
        if isinstance(value, dict):
            content = value.get("content") or []
            if content:
                return "\n".join(entry.get("text", "") for entry in content)
            structured = value.get("structuredContent") or {}
            if isinstance(structured, dict) and structured.get("result"):
                return str(structured["result"])
        return str(value)

    results = "".join(f'<pre>{esc(result_text(item))}</pre>' for item in trace["tool_results"])
    answer = esc(trace["answer"])
    prompt = esc(trace["prompt"])
    timeline = "".join(
        f'<li><b>{esc(str(e.get("author", "event")))}</b> · {esc(str(e.get("id", ""))[:12])}</li>'
        for e in trace["events"]
    )
    return f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ADK MCP Live Run</title>
<style>
:root{{--paper:#f4efe3;--ink:#201d1a;--red:#bd4c39;--card:#fffdfa;--muted:#756f67}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:18px/1.35 Segoe UI,Arial,sans-serif}}
main{{max-width:1180px;margin:auto;padding:24px 4vw}}header{{border-bottom:2px solid #d9d0c0;padding-bottom:22px;margin-bottom:20px}}.setup{{background:var(--card);border:1px solid #ded7ca;border-radius:14px;padding:16px 22px;margin-bottom:18px}}.setup summary{{font-weight:700;cursor:pointer;color:var(--red)}}.setup pre{{margin-top:12px}}
.kicker{{color:var(--red);font-weight:700;letter-spacing:.09em;text-transform:uppercase;font-size:14px}}
h1{{font-size:clamp(30px,3.6vw,44px);line-height:1.05;margin:10px 0}}.meta{{color:var(--muted);font-size:15px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}section{{background:var(--card);border:1px solid #ded7ca;border-radius:14px;padding:14px;box-shadow:0 8px 22px #3d291012}}
h2{{margin:0 0 12px;font-size:20px}}.step{{color:var(--red);font-weight:700;font-size:13px;letter-spacing:.08em;text-transform:uppercase}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f1eb;padding:12px;border-radius:9px;font:13px/1.4 Consolas,monospace;margin:0}}
.answer{{font-size:20px}}.timeline{{margin-top:12px}}li{{margin:5px 0;color:var(--muted)}}footer{{margin-top:12px;color:var(--muted);font-size:13px}}
@media(max-width:750px){{.grid{{grid-template-columns:1fr}}main{{padding:18px 18px}}}}
</style><main><header><div class="kicker">Google ADK · Local MCP trace</div><h1>One request, one filtered tool</h1><div class="meta">Agent: {esc(trace["agent"])} · Model: {esc(trace["model"])} · Live run {esc(trace["created_at_utc"][:19].replace("T", " "))} UTC</div></header>
<div class="grid"><section><div class="step">01 · Student request</div><h2>Ask the researcher</h2><pre>{prompt}</pre></section>
<section><div class="step">02 · MCP call</div><h2>Tool and arguments</h2>{calls}</section>
<section><div class="step">03 · Tool response</div><h2>Dated notes returned</h2>{results}</section>
<section><div class="step">04 · Agent answer</div><h2>Briefing from the notes</h2><div class="answer">{answer}</div></section></div>
<section class="timeline"><div class="step">Inspect</div><h2>ADK event sequence</h2><ol>{timeline}</ol></section>
<footer>The trace is generated from the live Google ADK Runner events. The Notes MCP server uses fictional teaching records and exposes a read-only search tool.</footer></main></html>'''


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    trace = asyncio.run(run())
    (OUTPUT_DIR / "live-adk-events.json").write_text(json.dumps(trace, indent=2, ensure_ascii=False), encoding="utf-8")
    (OUTPUT_DIR / "live-adk-trace.html").write_text(render_html(trace), encoding="utf-8")
    print(f"Live ADK run complete: {len(trace['events'])} events; {len(trace['tool_calls'])} MCP call(s); model {MODEL_ID}.")
    print(f"Trace page: {OUTPUT_DIR / 'live-adk-trace.html'}")
    print(f"Agent answer: {trace['answer']}")


if __name__ == "__main__":
    main()
