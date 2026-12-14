"""Local A2A teaching demo. Uses only the Python standard library."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime, timezone
import json, uuid
ROOT = Path(__file__).resolve().parent
CARD = (ROOT / ".well-known" / "agent-card.json").read_bytes()

class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, status, body, content_type):
        self.send_response(status); self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/":
            self.send_bytes(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/.well-known/agent-card.json":
            self.send_bytes(200, CARD, "application/json; charset=utf-8")
        else: self.send_bytes(404, b"Not found", "text/plain")
    def do_POST(self):
        if self.path != "/a2a": return self.send_bytes(404, b"Not found", "text/plain")
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
            if req.get("jsonrpc") != "2.0" or req.get("method") != "SendMessage":
                raise ValueError("Expected a JSON-RPC SendMessage request")
            msg = req.get("params", {}).get("message", {})
            text = " ".join(p.get("text", "") for p in msg.get("parts", []) if isinstance(p, dict))
            if not text.strip(): raise ValueError("Message must include text")
            task_id, context_id = str(uuid.uuid4()), str(uuid.uuid4())
            result = {
                "id": task_id,
                "contextId": context_id,
                "status": {"state": "TASK_STATE_COMPLETED", "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")},
                "artifacts": [{"artifactId": str(uuid.uuid4()), "name": "course-note.txt", "parts": [{"text": "A task tracks a unit of work and its state. An artifact is an output produced by that work. The Agent Card describes the agent's interface and advertised skills; the caller still decides whether to trust and use it."}], "metadata": {"sourceTopic": text[:160]}}]
            }
            body = json.dumps({"jsonrpc":"2.0", "id":req.get("id"), "result":{"task":result}}).encode()
            self.send_bytes(200, body, "application/json; charset=utf-8")
        except (ValueError, json.JSONDecodeError) as exc:
            body=json.dumps({"jsonrpc":"2.0","id":None,"error":{"code":-32600,"message":str(exc)}}).encode()
            self.send_bytes(400, body, "application/json; charset=utf-8")
    def log_message(self, *_): pass

if __name__ == "__main__":
    print("Demo ready at http://127.0.0.1:8765", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
