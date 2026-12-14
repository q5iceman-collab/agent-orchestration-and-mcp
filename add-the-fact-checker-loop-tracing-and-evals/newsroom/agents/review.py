"""The editor's side of the A2A call: send the draft ID to the remote fact-checker."""
import json
from uuid import uuid4

from google.adk.agents import SequentialAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents import tracing

CARD = "http://127.0.0.1:8741/.well-known/agent-card.json"


async def fact_check(draft_id):
    """One A2A task. The reply lists the weak sections, if any."""
    remote = RemoteA2aAgent(name="fact_checker", agent_card=CARD)
    lead = SequentialAgent(name="editor", sub_agents=[remote])
    sessions = InMemorySessionService()
    session = await sessions.create_session(app_name="newsroom", user_id="editor", session_id=str(uuid4()))
    runner = Runner(app_name="newsroom", agent=lead, session_service=sessions)
    request = {"draft_id": draft_id, "trace": tracing.carrier()}
    message = types.Content(role="user", parts=[types.Part(text=json.dumps(request))])
    try:
        async for event in runner.run_async(user_id="editor", session_id=session.id, new_message=message):
            for part in (event.content.parts if event.content else []):
                try:
                    reply = json.loads(part.text or "")
                except ValueError:
                    continue
                if isinstance(reply, dict) and "weak_sections" in reply:
                    return reply
                if isinstance(reply, dict) and "error" in reply:
                    raise RuntimeError(reply["error"])
        raise RuntimeError("The fact-checker ended without a report")
    finally:
        await runner.close()
