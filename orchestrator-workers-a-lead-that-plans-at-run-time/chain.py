"""Prompt chaining: outline -> check (code gate) -> draft each part (Gemini, free tier).

Run in the project folder:
  uv run chain.py "How to start a small herb garden"
  uv run chain.py "How to start a small herb garden" --parts 6   (asks for 6 parts, so the check fails)

Step 1 asks the model for an outline.
Step 2 is plain Python: it checks the outline before anything else runs.
Step 3 drafts each part of the outline, one model call per part.
If a step fails, the chain stops and tells you which step it was.
"""
import sys
import textwrap

from dotenv import load_dotenv
from google import genai

load_dotenv()
MODEL = "gemini-3.5-flash-lite"
client = genai.Client()


def ask(prompt):
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    return (reply.text or "").strip()


def outline(topic, parts):
    prompt = (
        f"Write an outline for a short beginner guide about: {topic}\n"
        f"Give exactly {parts} parts. One part per line. "
        "Each line is a short title of 8 words or fewer. "
        "No numbers, no bullets, no extra text."
    )
    return [line.strip("-*• ").strip() for line in ask(prompt).splitlines() if line.strip()]


def check(parts_list):
    """The gate: plain code, no model. Returns a problem, or None if the outline is fine."""
    if len(parts_list) != 3:
        return f"expected 3 parts, got {len(parts_list)}"
    for part in parts_list:
        if len(part.split()) > 8:
            return f"part is too long: {part}"
    return None


def draft(topic, part):
    prompt = (
        f"You are writing a short beginner guide about: {topic}\n"
        f"Write the section called '{part}' in two short, plain sentences."
    )
    return ask(prompt)


def main():
    if len(sys.argv) < 2:
        print('Usage: uv run chain.py "your topic" [--parts N]')
        sys.exit(1)
    topic = sys.argv[1]
    parts = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] == "--parts" else 3

    print("Step 1: outline")
    parts_list = outline(topic, parts)
    for part in parts_list:
        print("  -", part)

    print("Step 2: check the outline")
    problem = check(parts_list)
    if problem:
        print("  FAILED at step 2:", problem)
        print("  Stopped. Steps after this did not run.")
        sys.exit(1)
    print("  PASS")

    print("Step 3: draft each part")
    for part in parts_list:
        print(f"\n## {part}")
        print(textwrap.fill(draft(topic, part), 100))
    print("\nDone: all 3 steps passed.")


if __name__ == "__main__":
    main()
