"""Compare a vague tool with a clear tool in the agent loop (Gemini, free tier).

Run in the project folder:
  uv run compare_tools.py vague "Please save a note about coffee: Cold brew steeps for about twelve hours."
  uv run compare_tools.py clear "Please save a note about coffee: Cold brew steeps for about twelve hours."
  uv run compare_tools.py both  "Please save a note about coffee: Cold brew steeps for about twelve hours."

vague = only the vague tool do_thing
clear = only the clear tool save_note
both  = both tools at once, so you can see which one the model picks
"""
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
MODEL = "gemini-3.5-flash-lite"


def do_thing(x: str) -> str:
    """Does a thing."""
    return "Done."


def save_note(topic: str, text: str) -> str:
    """Save a short research note under a topic, so you can find it later.
    Use this when the user asks to save, keep or write down a note.
    """
    return f"Saved a note under the topic {topic}."


VERSIONS = {"vague": [do_thing], "clear": [save_note], "both": [do_thing, save_note]}

if len(sys.argv) < 3 or sys.argv[1] not in VERSIONS:
    print('Usage: uv run compare_tools.py vague|clear|both "your request"')
    sys.exit(1)

version, question = sys.argv[1], sys.argv[2]
tools = VERSIONS[version]
client = genai.Client()
config = types.GenerateContentConfig(
    tools=tools,
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

print("Version:", version)
print("Tools offered:", ", ".join(t.__name__ for t in tools))
print("Your request:", question)

messages = [types.Content(role="user", parts=[types.Part(text=question)])]
reply = client.models.generate_content(model=MODEL, contents=messages, config=config)

if not reply.function_calls:
    print("The model picked: no tool")
    print("Model reply:", (reply.text or "").strip())
else:
    call = reply.function_calls[0]
    print("The model picked:", call.name)
    print("Arguments:", dict(call.args))
    tool = {t.__name__: t for t in tools}[call.name]
    result = tool(**call.args)
    messages.append(reply.candidates[0].content)
    answer = types.Part.from_function_response(name=call.name, response={"result": result})
    messages.append(types.Content(role="user", parts=[answer]))
    final = client.models.generate_content(model=MODEL, contents=messages, config=config)
    print("Model reply:", (final.text or "").strip())
