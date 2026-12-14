"""Make a random API key for the online notes server, and keep it in .env (never in code or URLs).

uv run make_key.py          make a key if .env has none (the key stays hidden)
uv run make_key.py --new    replace the key
uv run make_key.py --print  print only the key, to hand it to another program
"""
import secrets
import sys
from pathlib import Path

ENV = Path(__file__).parent / ".env"
NAME = "NOTES_API_KEY"

lines = ENV.read_text(encoding="utf-8").splitlines() if ENV.exists() else []
current = next((l.split("=", 1)[1] for l in lines if l.startswith(NAME + "=")), "")

if "--print" in sys.argv:
    if not current:
        sys.exit("No key yet. Run: uv run make_key.py")
    print(current)
elif current and "--new" not in sys.argv:
    print(f"{NAME} is already in .env (hidden). Use --new to replace it.")
else:
    key = secrets.token_urlsafe(32)
    lines = [l for l in lines if not l.startswith(NAME + "=")] + [f"{NAME}={key}"]
    ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Saved a new {NAME} in .env (hidden).")
