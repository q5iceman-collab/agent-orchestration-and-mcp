"""Two ways to delegate the same flow: a handoff, or an agent used as a tool.

Run in the project folder:
  uv run delegate.py handoff   (the front desk hands the whole conversation to the notes agent)
  uv run delegate.py tools     (the front desk asks the notes agent one question and keeps control)
  uv run delegate.py compare   (compares the two saved transcripts, no model calls)
Free tier: one run makes about 5 calls. Wait a minute between runs.
"""
import asyncio
import json
import sys
from dataclasses import dataclass

from google.genai import types
from mcp import Client

from lead import MODEL, NOTES, READ_NOTES, gemini

USER_TURNS = ["Hi, I'm Sam. Please keep answers to one line.",
              "What do my notes say about coffee?",
              "Thanks!"]

TRANSFER = types.FunctionDeclaration(
    name="transfer_to_notes_agent",
    description="Hand the whole conversation to the notes agent. "
                "It reads the user's saved notes and talks to the user from now on.")
ASK = types.FunctionDeclaration(
    name="ask_notes_agent",
    description="Ask the notes agent one question about the user's saved notes. "
                "It sends a short answer back to you.",
    parameters_json_schema={"type": "object", "required": ["question"],
                            "properties": {"question": {"type": "string"}}})

DESK = ("You are the front desk. You cannot read the user's notes. "
        "For any question about the notes, use your tool. Answer in one short plain-text line.")
NOTES_AGENT = ("You are the notes agent. Saved note topics: coffee, meetings, tea. "
               "Use read_notes to get the facts. Use only facts from the notes. "
               "Answer in one short plain-text line.")


@dataclass
class Reply:
    text: str
    calls: list          # function calls the model asked for
    content: object      # the model's turn, to add to the history


async def generate(contents, system, tools):
    """One model call. Returns the text, any function calls, and the model's turn."""
    config = types.GenerateContentConfig(system_instruction=system,
                                         tools=[types.Tool(function_declarations=tools)])
    reply = await gemini.aio.models.generate_content(model=MODEL, contents=contents, config=config)
    return Reply((reply.text or "").strip() if not reply.function_calls else "",
                 list(reply.function_calls or []), reply.candidates[0].content)


async def read_notes(topic):
    async with Client(NOTES) as notes:
        return (await notes.read_resource(f"notes://{topic}")).contents[0].text


def show(who, contents):
    """Print the messages a specialist receives, one short line each."""
    for c in contents:
        name = "Sam" if c.role == "user" else who
        print(f"      {name}: {c.parts[0].text}")


def message(role, text):
    return types.Content(role=role, parts=[types.Part(text=text)])


async def notes_agent(contents):
    """The specialist: its own prompt, only read_notes. It sees only the contents it is given."""
    contents = list(contents)
    for _ in range(3):
        reply = await generate(contents, NOTES_AGENT, [READ_NOTES])
        if not reply.calls:
            return reply.text
        contents.append(reply.content)
        for call in reply.calls:
            print(f"    notes agent uses {call.name}(topic={call.args.get('topic')})")
            text = await read_notes(call.args.get("topic", ""))
            contents.append(types.Content(role="user", parts=[
                types.Part.from_function_response(name=call.name, response={"result": text})]))
    return "(no answer after 3 tries)"


async def handoff_flow():
    history, active, saw = [], "front desk", 0
    for turn in USER_TURNS:
        print(f"Sam: {turn}")
        history.append(message("user", turn))
        if active == "front desk":
            reply = await generate(history, DESK, [TRANSFER])
            if reply.calls:
                saw = len(history)
                print(f"  front desk calls {reply.calls[0].name}")
                print(f"    notes agent receives {saw} messages, the whole conversation:")
                show("front desk", history)
                active = "notes agent"
            else:
                history.append(message("model", reply.text))
                print(f"front desk: {reply.text}")
                continue
        answer = await notes_agent(history)
        history.append(message("model", answer))
        print(f"notes agent: {answer}")
    return {"holds": active, "saw": saw, "back": "nothing, it answered Sam itself"}


async def tools_flow():
    history, saw, back = [], 0, ""
    for turn in USER_TURNS:
        print(f"Sam: {turn}")
        history.append(message("user", turn))
        reply = await generate(history, DESK, [ASK])
        while reply.calls:
            call = reply.calls[0]
            question = call.args.get("question", "")
            print(f"  front desk calls {call.name}(question={question})")
            saw = 1
            asked = [message("user", question)]
            print("    notes agent receives 1 message, the question only:")
            for c in asked:
                print(f"      front desk: {c.parts[0].text}")
            back = await notes_agent(asked)
            print(f"    back to the front desk: {back}")
            history.append(reply.content)
            history.append(types.Content(role="user", parts=[
                types.Part.from_function_response(name=call.name, response={"result": back})]))
            reply = await generate(history, DESK, [ASK])
        history.append(message("model", reply.text))
        print(f"front desk: {reply.text}")
    return {"holds": "front desk", "saw": saw, "back": "one short result" if back else "nothing"}


def count(n):
    return f"{n} message" + ("" if n == 1 else "s")


def compare():
    """Put the two saved transcripts side by side."""
    try:
        runs = {m: json.load(open(f"transcript-{m}.json")) for m in ("handoff", "tools")}
    except FileNotFoundError:
        sys.exit("Run   uv run delegate.py handoff   and   uv run delegate.py tools   first.")
    h, t = runs["handoff"], runs["tools"]
    print(f"{'':34}{'handoff':18}agents as tools")
    print(f"{'Who holds the conversation':34}{h['holds']:18}{t['holds']}")
    print(f"{'What the notes agent saw':34}{count(h['saw']):18}{count(t['saw'])}")
    print(f"{'What came back to the front desk':34}{h['back'].split(',')[0]:18}{t['back']}")


async def main(mode):
    print(f"Mode: {mode}\n")
    result = await (handoff_flow() if mode == "handoff" else tools_flow())
    print("\nWho holds the conversation now:", result["holds"])
    print("What the notes agent saw:", count(result["saw"]))
    print("What came back to the front desk:", result["back"])
    json.dump(result, open(f"transcript-{mode}.json", "w"), indent=1)
    return result


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "handoff"
    if mode == "compare":
        compare()
    elif mode in ("handoff", "tools"):
        asyncio.run(main(mode))
    else:
        sys.exit("Use: uv run delegate.py handoff, tools or compare")
