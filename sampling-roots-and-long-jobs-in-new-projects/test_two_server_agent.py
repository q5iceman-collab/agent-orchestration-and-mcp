"""Check the two-server agent without watching the screen.

Run it from this folder:  uv run test_two_server_agent.py
It runs two_server_agent.py, checks that tools from both servers are loaded with their prefix,
and that each call was sent to the right server. It puts notes/files.md back the way it was.
It uses your Gemini API key from .env (free tier).
"""
import subprocess
import sys
from pathlib import Path

note = Path("notes/files.md")
before = note.read_text(encoding="utf-8") if note.exists() else None

run = subprocess.run([sys.executable, "two_server_agent.py"], capture_output=True, text=True, encoding="utf-8")
out = run.stdout

checks = [
    ("Tools loaded from both servers:", "lists the tools loaded from both servers"),
    ("- notes: notes_save_note", "loads the notes tool with the notes_ prefix"),
    ("- files: files_", "loads the filesystem tools with the files_ prefix"),
    ("Gemini asks for: files_list_directory", "Gemini asks for the files_list_directory tool"),
    ("-> sent to the files server as list_directory", "routes the files call to the files server"),
    ("Gemini asks for: notes_save_note", "Gemini asks for the notes_save_note tool"),
    ("-> sent to the notes server as save_note", "routes the notes call to the notes server"),
    ("Answer:", "prints the final answer"),
]
failed = [why for text, why in checks if text not in out]
if run.returncode != 0:
    failed.append("two_server_agent.py ran without errors (if Gemini was busy, wait and try again)")

if before is None:
    note.unlink(missing_ok=True)
else:
    note.write_text(before, encoding="utf-8")

if failed:
    print("FAIL: " + "; ".join(failed))
    sys.exit(1)
print("PASS: tools from both servers are loaded with a prefix, and each call went to the right server")
