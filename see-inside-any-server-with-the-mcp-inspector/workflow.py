from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

def get_note(topic):
    return "Launch day is March 14. The draft post is due Friday."

note = get_note("launch")
prompt = "Turn this note into one friendly reminder: " + note
reply = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
print("tokens used:", reply.usage_metadata.total_token_count)
print(reply.text)
