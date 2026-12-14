"""Check the elicitation demo without watching the screen.

Run it from this folder:  uv run test_elicitation.py
It runs ask_client.py three times with typed answers: accept, decline,
and a date that is not a date. Nothing in notes/ is changed.
"""
import subprocess
import sys


def run(answers: str) -> str:
    done = subprocess.run(
        [sys.executable, "ask_client.py"],
        input=answers, capture_output=True, text=True, encoding="utf-8",
    )
    return done.stdout + done.stderr


checks = []
out = run("2026-11-10\n2026-11-30\ny\ny\n")
checks += [
    ("Protocol version: 2026-07-28" in out, "connects on the 2026-07-28 spec"),
    ("The server asks:\n  Which dates should I search?" in out, "the server asks for dates"),
    ("Found 2 meetings notes, 2026-11-10 to 2026-11-30:" in out, "accept: the search runs with the dates"),
    ("- 2026-11-12 Picked Python for the first server." in out, "accept: finds the 12 November note"),
    ("Secure page: https://notes.example.com/keys" in out, "URL mode: shows the secure page"),
    ("Finish adding your key in the browser." in out, "URL mode: accept means go to the page"),
]
out = run("2026-11-10\n2026-11-30\nn\nn\n")
checks += [
    ("No dates (decline), so no search was run." in out, "decline: no search"),
    ("No key added." in out, "URL mode: decline"),
]
out = run("2026-11-10\n2026-11-30\nc\nn\n")
checks += [("No dates (cancel), so no search was run." in out, "cancel: no search")]
out = run("soon\nlater\ny\nn\n")
checks += [("does not match the requested schema" in out, "a bad date is rejected by the server")]

failed = [why for ok, why in checks if not ok]
if failed:
    print("FAIL: " + "; ".join(failed))
    sys.exit(1)
print(f"PASS: all {len(checks)} elicitation checks (accept, decline, cancel, bad date, URL mode)")
