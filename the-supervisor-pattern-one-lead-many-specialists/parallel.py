"""Parallelization: run several model calls at the same time with asyncio (Gemini Flash-Lite, free tier).

Run in the project folder:
  uv run parallel.py            (sectioning: three research calls, one by one, then all at once)
  uv run parallel.py --vote     (voting: five runs answer the same question, the majority wins)

Free tier: these runs make 6 and 5 calls. If you see 429, wait a minute and run again.
"""
import asyncio
import sys
import time
from collections import Counter

from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

TOPIC = "starting a small podcast"
ANGLES = ["the costs", "the time it takes each week", "common beginner mistakes"]


async def research(angle):
    """One research call: the async client (client.aio) lets other calls run while this one waits."""
    prompt = f"Give three bullet points about {angle} of {TOPIC}. Under 12 words each, plain text, no intro."
    reply = await client.aio.models.generate_content(model=MODEL, contents=prompt)
    return reply.text.strip()


async def one_by_one():
    results = []
    for angle in ANGLES:
        results.append(await research(angle))   # waits for each call before starting the next
    return results


async def all_at_once():
    return await asyncio.gather(*(research(angle) for angle in ANGLES))   # starts all three together


def merge(results):
    """Merge in plain code: one section per angle."""
    return "\n".join(f"## {angle.capitalize()}\n{text}\n" for angle, text in zip(ANGLES, results))


async def timed(label, job):
    start = time.perf_counter()
    results = await job()
    seconds = time.perf_counter() - start
    print(f"{label:<12} {seconds:5.1f} s")
    return results, seconds


async def sectioning():
    print(f"Research: {TOPIC} ({len(ANGLES)} calls)")
    _, slow = await timed("One by one:", one_by_one)
    results, fast = await timed("All at once:", all_at_once)
    print(f"Saved {slow - fast:.1f} s ({slow / fast:.1f}x faster)\n")
    print(merge(results))


QUESTION = ("Is this message a scam? Reply with one word, YES or NO.\n"
            "Message: Your parcel is on hold. Confirm your address here to get it delivered: bit.ly/parcel-help")


async def vote(runs=5):
    async def ask():
        reply = await client.aio.models.generate_content(model=MODEL, contents=QUESTION)
        return reply.text.strip().upper().strip(".")
    answers = await asyncio.gather(*(ask() for _ in range(runs)))
    counts = Counter(answers)
    print(f"Voting: {runs} runs, same question")
    print("Answers:", ", ".join(answers))
    winner, n = counts.most_common(1)[0]
    print(f"Majority: {winner} ({n} of {runs} votes)")


if __name__ == "__main__":
    asyncio.run(vote() if "--vote" in sys.argv[1:] else sectioning())
