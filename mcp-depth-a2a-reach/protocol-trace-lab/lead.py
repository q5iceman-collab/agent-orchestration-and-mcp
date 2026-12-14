"""A deterministic lead delegates its one verification step to a remote specialist."""
import json
from uuid import uuid4
from google.adk.agents import SequentialAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from trace_events import record

CARD = "http://127.0.0.1:8741/.well-known/agent-card.json"

async def check(claimed_date, source_id="PILOT-07"):
    remote = RemoteA2aAgent(name="remote_checker", agent_card=CARD)
    lead = SequentialAgent(name="briefing_lead", sub_agents=[remote])
    sessions = InMemorySessionService()
    session = await sessions.create_session(app_name="briefing", user_id="editor", session_id=str(uuid4()))
    runner = Runner(app_name="briefing", agent=lead, session_service=sessions)
    request = {"source_id": source_id, "claimed_launch_date": claimed_date}
    content = types.Content(role="user", parts=[types.Part(text=json.dumps(request))])
    try:
        record('A2A', 'Lead sends work', 'The lead sends a claim to the remote checker, not to a tool.', 'lead.py / RemoteA2aAgent')
        async for event in runner.run_async(user_id="editor", session_id=session.id, new_message=content):
            for part in (event.content.parts if event.content else []):
                if part.text:
                    try:
                        receipt = json.loads(part.text)
                    except ValueError:
                        continue
                    if isinstance(receipt, dict) and "verdict" in receipt:
                        record('A2A', 'Lead receives verdict', 'The remote agent returns a verdict and source quote.', 'lead.py / Runner')
                        return receipt
        raise RuntimeError("The remote call ended without a verification receipt.")
    finally:
        await runner.close()

if __name__ == "__main__":
    import asyncio, sys
    print(json.dumps(asyncio.run(check(sys.argv[1] if len(sys.argv)>1 else "2026-05-12")), indent=2))
