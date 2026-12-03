"""Send the tools request to the cafe server over stdio.

This little script plays the app (the host). It starts cafe_server.py as a child
program, then passes it the messages in stdio-messages.txt, one by one.
Run it in the project folder with:  uv run ask_stdio.py
Each message you send is printed after "client >", each reply after "server <".
"""
import json
import subprocess
import sys

with open("stdio-messages.txt", encoding="utf-8") as f:
    messages = [line.strip() for line in f if line.strip()]

server = subprocess.Popen(
    [sys.executable, "cafe_server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
    bufsize=1,
)

for line in messages:
    print("client >", line)
    server.stdin.write(line + "\n")
    server.stdin.flush()
    if "id" in json.loads(line):             # a request: wait for its reply
        print("server <", server.stdout.readline().strip())
    else:                                     # a notice: no id, so no reply
        print("server <  (no reply: a notice has no id)")

server.stdin.close()                          # end of input: the server stops
server.wait(timeout=30)
