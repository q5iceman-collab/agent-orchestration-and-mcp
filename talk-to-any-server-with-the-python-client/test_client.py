"""Check the Python client script without watching the screen.

Run it from this folder:  uv run test_client.py
It runs client_demo.py, checks the output, and puts notes/tea.md back the way it was.
"""
import subprocess
import sys
from pathlib import Path

tea = Path("notes/tea.md")
before = tea.read_text(encoding="utf-8") if tea.exists() else None

run = subprocess.run([sys.executable, "client_demo.py"], capture_output=True, text=True, encoding="utf-8")
out = run.stdout

checks = [
    ("Connected to: research-notes", "connects to the Research Notes server"),
    ("- save_note:", "lists the save_note tool"),
    ("- topic: tea", "calls save_note and shows the topic"),
    ("- file: notes/tea.md", "shows the file"),
    ("- note_count:", "shows the note count"),
    ("- message: Saved your note to notes/tea.md.", "shows the message"),
]
failed = [why for text, why in checks if text not in out]
if run.returncode != 0:
    print(run.stderr)
    failed.append("client_demo.py ran without errors")

if before is None:
    tea.unlink(missing_ok=True)
else:
    tea.write_text(before, encoding="utf-8")

if failed:
    print("FAIL: " + "; ".join(failed))
    sys.exit(1)
print("PASS: the Python client connects, lists the tools and calls save_note")
