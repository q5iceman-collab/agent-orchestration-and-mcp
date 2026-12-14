from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()

reply = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say hello to my new AI agent team in one short sentence.",
)
print(reply.text)
