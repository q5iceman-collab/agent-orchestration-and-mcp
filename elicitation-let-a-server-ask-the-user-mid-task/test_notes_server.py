"""Check notes_server.py without any app: list its tools, then save one note.

Run it in the project folder with:  uv run test_notes_server.py
It starts notes_server.py, prints the input schema made from the type hints and docstring,
calls save_note once, and prints PASS if the note landed in notes/.
"""
import json
import subprocess
import sys
from pathlib import Path

server = subprocess.Popen([sys.executable, "notes_server.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8", bufsize=1)

def send(msg):
    server.stdin.write(json.dumps(msg) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline()) if "id" in msg else None

send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25", "capabilities": {},
      "clientInfo": {"name": "test", "version": "1.0"}}})
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
tools = send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
tool = next(t for t in tools if t["name"] == "save_note")
print("Tool:", tool["name"])
print("Description:", tool["description"])
print("Input schema:", json.dumps(tool["inputSchema"]["properties"]), "required:", tool["inputSchema"]["required"])
schema = tool.get("outputSchema") or {}
print("Output schema:", json.dumps(schema))
reply = send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
              "params": {"name": "save_note", "arguments": {"topic": "test", "text": "The notes server works."}}})
result = reply["result"]
text = ""
for block in result.get("content") or []:
    text += block.get("text") or ""
structured = result.get("structuredContent") or {}
print("Result text:", text)
print("Structured:", json.dumps(structured))
server.stdin.close()
server.wait(timeout=30)
ok = "The notes server works." in (Path(__file__).parent / "notes" / "test.md").read_text(encoding="utf-8")
print("PASS: the note is in notes/test.md" if ok else "FAIL: the note was not saved")
sys.exit(0 if ok else 1)
