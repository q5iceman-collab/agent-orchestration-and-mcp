"""Send one request file to a cafe server running at a web address.

The newest rules put the version on every request. This helper reads it from the file
and adds the two short labels (headers) the server wants: the version and the method.

Run it in the project folder with:  uv run ask_modern.py order-request.json
For a second copy of the server:    uv run ask_modern.py order-request.json 8001
"""
import json
import sys
import urllib.error
import urllib.request

path = sys.argv[1]
port = sys.argv[2] if len(sys.argv) > 2 else "8000"
with open(path, encoding="utf-8") as f:
    body = f.read().strip()
request = json.loads(body)
params = request.get("params", {})
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
    "Mcp-Protocol-Version": params["_meta"]["io.modelcontextprotocol/protocolVersion"],
    "Mcp-Method": request["method"],
}
if "name" in params:                          # a tool call also names the tool
    headers["Mcp-Name"] = params["name"]
call = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=body.encode("utf-8"), headers=headers)
try:
    with urllib.request.urlopen(call, timeout=10) as reply:
        text = reply.read().decode("utf-8")
except urllib.error.HTTPError as err:          # the server answered with an error
    text = err.read().decode("utf-8")
except urllib.error.URLError:
    raise SystemExit(f"Could not reach a server on port {port}. Is it running?")
print(f"port {port} <", text.strip())
