"""Checks for chain.py. The gate checks need no key. The live chain runs only when GEMINI_API_KEY is set (in .env).
Run: uv run test_chain.py"""
import os
import subprocess
import sys

from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault("GEMINI_API_KEY", "placeholder-for-import")
from chain import check  # noqa: E402

ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("PASS" if good else "FAIL") + ":", name, "->", got)

expect("3 short parts pass", check(["Pick a sunny spot", "Plant the seeds", "Water and harvest"]), None)
expect("6 parts fail", check(["a", "b", "c", "d", "e", "f"]), "expected 3 parts, got 6")
expect("a long part fails", check(["one", "two", "this title has far more than eight words in it"]),
       "part is too long: this title has far more than eight words in it")

if os.environ["GEMINI_API_KEY"] != "placeholder-for-import":
    r = subprocess.run([sys.executable, "chain.py", "How to start a small herb garden"], capture_output=True, text=True)
    expect("live chain passes all 3 steps", "Done: all 3 steps passed." in r.stdout, True)
    r = subprocess.run([sys.executable, "chain.py", "How to start a small herb garden", "--parts", "6"], capture_output=True, text=True)
    expect("live chain stops at step 2", "FAILED at step 2" in r.stdout and "## " not in r.stdout, True)
else:
    print("SKIP: no GEMINI_API_KEY in .env, so the live chain was not run")
print("ALL PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
