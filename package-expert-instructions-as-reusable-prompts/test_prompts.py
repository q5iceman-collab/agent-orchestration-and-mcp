"""Check the prompts in notes_server.py without any app.

Run it in the project folder with:  uv run test_prompts.py
It starts notes_server.py, lists its prompts, gets summarize-notes for coffee
(short, then long) and draft-outline for tea, and prints PASS if each request
contains the right topic, length and saved notes.
"""
import json
import subprocess
import sys

server = subprocess.Popen([sys.executable, "notes_server.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8", bufsize=1)

def send(msg):
    server.stdin.write(json.dumps(msg) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline()) if "id" in msg else None

send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {},
      "clientInfo": {"name": "test", "version": "1.0"}}})
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
prompts = send({"jsonrpc": "2.0", "id": 2, "method": "prompts/list"})["result"]["prompts"]
for p in prompts:
    args = ", ".join(a["name"] + ("" if a.get("required") else " (optional)") for a in p.get("arguments", []))
    print(f"Prompt: {p['name']}   arguments: {args}")

checks = [
    ("summarize-notes", {"topic": "coffee", "length": "short"}, ["about coffee in a short summary", "Cold brew"]),
    ("summarize-notes", {"topic": "coffee", "length": "long"}, ["about coffee in a long summary", "Cold brew"]),
    ("draft-outline", {"topic": "tea", "length": "short"}, ["short outline for an article about tea", "Green tea"]),
]
ok = True
for i, (name, args, wants) in enumerate(checks, 3):
    r = send({"jsonrpc": "2.0", "id": i, "method": "prompts/get", "params": {"name": name, "arguments": args}})
    text = r["result"]["messages"][0]["content"]["text"]
    good = all(w in text for w in wants)
    ok = ok and good
    print(f"\n== {name} {args}")
    print(text)
    print("PASS" if good else "FAIL")
server.stdin.close()
server.wait(timeout=30)
print("\nPASS: all prompts work" if ok else "\nFAIL: check the prompts in notes_server.py")