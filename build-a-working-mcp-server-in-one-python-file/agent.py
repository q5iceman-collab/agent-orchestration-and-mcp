import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

NOTES = {"launch": "Launch day is March 14. The draft post is due Friday."}

def get_note(topic: str) -> str:
    """Return the saved note for a topic."""
    return NOTES.get(topic, "No note found.")

config = types.GenerateContentConfig(
    tools=[get_note],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

question = sys.argv[1]
messages = [types.Content(role="user", parts=[types.Part(text=question)])]

while True:
    reply = client.models.generate_content(model=MODEL, contents=messages, config=config)
    print("tokens used:", reply.usage_metadata.total_token_count)
    if not reply.function_calls:
        print(reply.text)
        break
    call = reply.function_calls[0]
    print("tool call:", call.name, call.args)
    result = get_note(**call.args)
    messages.append(reply.candidates[0].content)
    answer = types.Part.from_function_response(name=call.name, response={"result": result})
    messages.append(types.Content(role="user", parts=[answer]))
