"""Checks for compare.py. The first checks need no key: a stand-in model with fixed token counts.
The live run happens only when GEMINI_API_KEY is set (in .env).
Run: uv run test_compare.py"""
import asyncio
import os
import subprocess
import sys
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
if not live:
    os.environ["GEMINI_API_KEY"] = "placeholder-for-import"   # lets compare.py import without a key
import compare  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

expect("a full answer covers all 5 facts",
       compare.facts_found("Kickoff, picked Python, agent loop demo. Cold brew and espresso."), 5)
expect("a vague answer covers fewer facts", compare.facts_found("The team had meetings and likes coffee."), 0)

async def fake(**request):
    return SimpleNamespace(usage_metadata=SimpleNamespace(total_token_count=100))

async def two_calls():
    await compare.counted(model="m", contents="a")
    await compare.counted(model="m", contents="b")
    return "kickoff and espresso"

real = compare.ask_model
compare.ask_model = fake
result = asyncio.run(compare.measure("Stand-in", two_calls()))
compare.ask_model = real
expect("the meter counts every model call", result["calls"], 2)
expect("the meter adds up the tokens each reply reports", result["tokens"], 200)
expect("measure scores the answer against the facts", result["facts"], 2)

if live:
    r = subprocess.run([sys.executable, "compare.py"], capture_output=True, text=True)
    expect("live run: prints the comparison table for both ways",
           all(s in r.stdout for s in ("Model calls", "Tokens", "Time (seconds)", "Facts (of 5)", "times the tokens")), True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live run was skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
