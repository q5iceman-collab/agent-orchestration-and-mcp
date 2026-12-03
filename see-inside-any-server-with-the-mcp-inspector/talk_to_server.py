"""Play the MCP client: start the time server, then send it
the messages in mcp-messages.txt, one by one.

Run it from the agent-team folder:  uv run talk_to_server.py
Each line you send is printed after "client >", each reply after "server <".
"""
import json
import shutil
import subprocess

uvx = shutil.which("uvx")
if uvx is None:
    raise SystemExit("uvx was not found. Install uv first (see the setup lecture).")

server = subprocess.Popen(
    [uvx, "mcp-server-time"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
    bufsize=1,
)

with open("mcp-messages.txt", encoding="utf-8") as f:
    messages = [line.strip() for line in f if line.strip()]

for line in messages:
    print("client >", line)
    server.stdin.write(line + "\n")
    server.stdin.flush()
    if "id" in json.loads(line):            # a request: wait for its reply
        print("server <", server.stdout.readline().strip())
    else:                                   # a notice: no id, so no reply
        print("server <  (no reply: a notice has no id)")
    print()

server.stdin.close()                         # end of input: the server stops
server.wait(timeout=30)
