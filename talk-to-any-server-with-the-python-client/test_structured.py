"""Check typed results and clean errors on notes_server.py without any app.

Run it in the project folder with:  uv run test_structured.py
It starts notes_server.py, checks that save_note publishes an output schema,
calls it with a real note, then calls it with empty text, and prints PASS if
the result has named fields and the error message tells you what to do next.
"""
import json
import subprocess
import sys
from pathlib import Path

server = subprocess.Popen(
    [sys.executable, "notes_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
    bufsize=1,
)


def send(msg):
    server.stdin.write(json.dumps(msg) + "\n")
    server.stdin.flush()
    return json.loads(server.stdout.readline()) if "id" in msg else None


send({"jsonrpc": "2.0", "id": 1, "method": "initialize",
      "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                 "clientInfo": {"name": "test", "version": "1.0"}}})
send({"jsonrpc": "2.0", "method": "notifications/initialized"})

tools = send({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})["result"]["tools"]
tool = next(t for t in tools if t["name"] == "save_note")
schema = tool.get("outputSchema") or tool.get("output_schema") or {}
props = (schema.get("properties") or schema.get("$defs") or {})
# dataclass schema may nest under $defs/SaveResult or be flat
if "topic" not in props:
    defs = schema.get("$defs") or schema.get("definitions") or {}
    for v in defs.values():
        if "topic" in (v.get("properties") or {}):
            props = v["properties"]
            break
    if "topic" not in props and schema.get("properties"):
        props = schema["properties"]

print("Tool:", tool["name"])
print("Output schema:", json.dumps(schema, indent=2))
fields = set(props)
print("Fields:", ", ".join(sorted(fields)))
ok_schema = {"topic", "file", "note_count", "message"}.issubset(fields)
print("SCHEMA:", "PASS" if ok_schema else "FAIL")

# unique topic so the test does not depend on earlier notes
topic = "structuredtest"
text = "Typed results have named fields."
reply = send({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
              "params": {"name": "save_note", "arguments": {"topic": topic, "text": text}}})
result = reply["result"]
structured = result.get("structuredContent") or result.get("structured_content") or {}
print("\n== save_note (good call)")
print("structuredContent:", json.dumps(structured, indent=2))
print("isError:", result.get("isError"))
ok_save = (
    not result.get("isError")
    and structured.get("topic") == topic
    and "structuredtest.md" in str(structured.get("file", ""))
    and int(structured.get("note_count") or 0) >= 1
    and "Saved your note" in str(structured.get("message", ""))
)
saved = Path(__file__).parent / "notes" / "structuredtest.md"
ok_file = saved.exists() and text in saved.read_text(encoding="utf-8")
print("SAVE:", "PASS" if ok_save and ok_file else "FAIL")

err = send({"jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "save_note", "arguments": {"topic": "coffee", "text": "   "}}})
err_result = err["result"]
err_text = ""
for block in err_result.get("content") or []:
    err_text += block.get("text") or ""
print("\n== save_note (empty text)")
print("isError:", err_result.get("isError"))
print("message:", err_text)
ok_err = bool(err_result.get("isError")) and "Please give the note text" in err_text and "try save_note again" in err_text
print("ERROR:", "PASS" if ok_err else "FAIL")

server.stdin.close()
server.wait(timeout=30)

ok = ok_schema and ok_save and ok_file and ok_err
print("\nPASS: typed result and clean error work" if ok else "\nFAIL: check notes_server.py")
sys.exit(0 if ok else 1)
