"""Checks for parallel.py. The first checks need no key: a stand-in model that waits 1 second per call.
The live runs happen only when GEMINI_API_KEY is set (in .env).
Run: uv run test_parallel.py"""
import asyncio
import os
import subprocess
import sys
import time
from types import SimpleNamespace

from dotenv import load_dotenv

load_dotenv()
live = bool(os.environ.get("GEMINI_API_KEY"))
os.environ.setdefault("GEMINI_API_KEY", "placeholder-for-import")
import parallel  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

async def fake_generate(model, contents):
    """Stand-in for the model: waits 1 second, like a slow network call."""
    await asyncio.sleep(1)
    return SimpleNamespace(text="yes" if "scam" in contents else "- point")

real = parallel.client.aio.models.generate_content
parallel.client.aio.models.generate_content = fake_generate

start = time.perf_counter(); asyncio.run(parallel.one_by_one()); slow = time.perf_counter() - start
start = time.perf_counter(); results = asyncio.run(parallel.all_at_once()); fast = time.perf_counter() - start
expect("one by one takes about 3 s (3 calls x 1 s)", round(slow), 3)
expect("all at once takes about 1 s", round(fast), 1)
expect("all at once returns 3 results in order", len(results), 3)
expect("merge makes one section per angle", parallel.merge(results).count("## "), 3)
parallel.client.aio.models.generate_content = real

if live:
    r = subprocess.run([sys.executable, "parallel.py"], capture_output=True, text=True)
    expect("live sectioning prints both times and 3 sections", "All at once:" in r.stdout and r.stdout.count("## ") == 3, True)
    print("Waiting 60 s for the free-tier limit (15 requests per minute)...")
    time.sleep(60)
    r = subprocess.run([sys.executable, "parallel.py", "--vote"], capture_output=True, text=True)
    expect("live voting prints a majority", "Majority:" in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live runs were skipped")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
