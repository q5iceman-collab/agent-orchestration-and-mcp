"""Checks for router.py. The first checks need no key (they use a fake model reply and your notes server).
The live run happens only when GEMINI_API_KEY is set (in .env).
Run: uv run test_router.py"""
import asyncio
import os
import subprocess
import sys
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
os.environ.setdefault("GEMINI_API_KEY", "placeholder-for-import")
import router  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

def fake(text, tokens_in, tokens_out):
    """Stand-in for the model, so these checks need no key."""
    usage = SimpleNamespace(prompt_token_count=tokens_in, candidates_token_count=tokens_out, thoughts_token_count=0)
    reply = SimpleNamespace(text=text, usage_metadata=usage)
    return lambda model, contents: reply

real = router.client.models.generate_content
router.client.models.generate_content = fake("easy", 50, 1)
expect("label 'easy' -> EASY", router.classify("What is 2 + 2?")[0], "EASY")
router.client.models.generate_content = fake("Hmm, not sure", 50, 3)
expect("unknown label -> HARD (safe default)", router.classify("anything")[0], "HARD")
router.client.models.generate_content = fake("x", 1_000_000, 0)
expect("1 million input tokens on Flash-Lite cost $0.30", round(router.ask(router.SMALL, "x")[3], 2), 0.30)
router.client.models.generate_content = fake("x", 0, 1_000_000)
expect("1 million output tokens on the bigger model cost $3.75", round(router.ask(router.BIG, "x")[3], 2), 3.75)
router.client.models.generate_content = real
expect("NOTES route reads tea.md from the notes server", "Green tea" in asyncio.run(router.from_notes("What did I save about tea?")), True)

if live:
    r = subprocess.run([sys.executable, "router.py"], capture_output=True, text=True)
    expect("live run: all three routes", all(f"Route: {x}" in r.stdout for x in ("EASY", "HARD", "NOTES")), True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live run was skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
