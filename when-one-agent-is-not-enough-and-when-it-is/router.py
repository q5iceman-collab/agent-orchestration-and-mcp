"""Routing: a classifier step sends each request to the right specialist (Gemini, free tier + your MCP server).

Run in the project folder:
  uv run router.py                     (routes three sample requests)
  uv run router.py "your request"      (routes one request)
  uv run router.py --compare "What is the capital of Canada?"   (same question on both models)

Routes:
  EASY  -> the small model, gemini-3.5-flash-lite, with a short-answer prompt
  HARD  -> the bigger model, gemini-3.8-flash, with a step-by-step prompt
  NOTES -> your notes MCP server (no answer model at all)
Each model call prints its token counts from usage_metadata, and what it would cost on the paid tier.
"""
import asyncio
import sys
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors
from mcp import Client, StdioServerParameters

load_dotenv()
client = genai.Client()

SMALL = "gemini-3.5-flash-lite"
BIG = "gemini-3.8-flash"
# Paid-tier list prices in US dollars per 1 million tokens (input, output incl. thinking),
# from ai.google.dev/gemini-api/docs/pricing, checked December 2026. The free tier costs $0.
PRICE = {SMALL: (0.30, 2.50), BIG: (0.75, 3.75)}

SAMPLES = [
    "What is the capital of Canada?",
    "Plan a three-day study schedule to learn Python basics, and explain why.",
    "What did I save about tea?",
]


def ask(model, prompt):
    for attempt in range(4):  # the free tier is sometimes busy (503), so wait and try again
        try:
            reply = client.models.generate_content(model=model, contents=prompt)
            break
        except errors.ServerError:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    u = reply.usage_metadata
    tokens_in = u.prompt_token_count or 0
    tokens_out = (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)
    price_in, price_out = PRICE[model]
    cost = (tokens_in * price_in + tokens_out * price_out) / 1_000_000
    return (reply.text or "").strip(), tokens_in, tokens_out, cost


def classify(request):
    """Step 1: the small model reads the request and picks one label."""
    prompt = (
        "Sort this request into one group. Reply with one word only.\n"
        "EASY: a quick fact or a short answer.\n"
        "HARD: needs planning, reasoning or several steps.\n"
        "NOTES: asks about notes the user saved.\n"
        f"Request: {request}"
    )
    label, tokens_in, tokens_out, cost = ask(SMALL, prompt)
    label = label.upper().strip(" .")
    return (label if label in ("EASY", "HARD", "NOTES") else "HARD"), tokens_in + tokens_out


async def from_notes(request):
    """NOTES route: read the saved notes from your MCP server. No model call."""
    server = StdioServerParameters(command="uv", args=["run", "notes_server.py"])
    async with Client(server) as mcp:
        topics = (await mcp.read_resource("notes://list")).contents[0].text.split()
        topic = next((t for t in topics if t in request.lower()), None)
        if topic is None:
            return "No saved topic matches this request."
        return (await mcp.read_resource(f"notes://{topic}")).contents[0].text.strip()


def short(text, n=150):
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 3] + "..."


def route(request):
    label, used = classify(request)
    print(f"\nRequest: {request}")
    print(f"  Route: {label}   (classifier used {used} tokens)")
    if label == "NOTES":
        print("  Specialist: notes MCP server")
        print("  Answer:", short(asyncio.run(from_notes(request))))
        print("  Tokens: 0 (no answer model)")
        return 0.0
    model = SMALL if label == "EASY" else BIG
    prompt = ("Answer in one short sentence: " if label == "EASY"
              else "Think it through, then answer in five short lines: ") + request
    text, tokens_in, tokens_out, cost = ask(model, prompt)
    print(f"  Specialist: {model}")
    print("  Answer:", short(text))
    print(f"  Tokens: {tokens_in} in, {tokens_out} out   Paid-tier cost: ${cost:.6f}")
    return cost


def compare(request):
    print(f"Same question on both models: {request}")
    for model in (SMALL, BIG):
        text, tokens_in, tokens_out, cost = ask(model, "Answer in one short sentence: " + request)
        print(f"  {model:22} {tokens_in:4} in, {tokens_out:4} out   ${cost:.6f}   {short(text, 60)}")


def main():
    args = sys.argv[1:]
    if args[:1] == ["--compare"]:
        compare(args[1] if len(args) > 1 else SAMPLES[0])
        return
    for request in (args or SAMPLES):
        route(request)


if __name__ == "__main__":
    main()
