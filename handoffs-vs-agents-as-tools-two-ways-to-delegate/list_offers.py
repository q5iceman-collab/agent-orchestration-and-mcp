"""Easy option: ask the cafe server what it offers, and print the answer in plain words.

It starts cafe_server.py, says hello, then asks for its tools, resources and prompts.
Run it in the project folder with:  uv run list_offers.py
"""
import json
import subprocess
import sys

MESSAGES = [line for line in open("cafe-messages.txt", encoding="utf-8").read().splitlines() if line.strip()]
GROUPS = {
    2: ("TOOLS", "actions; the AI model chooses them", "tools"),
    3: ("RESOURCES", "things to read; the app attaches them", "resources"),
    4: ("PROMPTS", "ready-made requests; you pick them", "prompts"),
}

server = subprocess.Popen([sys.executable, "cafe_server.py"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True, encoding="utf-8")
replies = {}
for line in MESSAGES:
    message = json.loads(line)
    server.stdin.write(line + "\n")
    server.stdin.flush()
    if "id" in message:                      # requests get a reply with the same ID; a notice gets none
        while True:
            reply = json.loads(server.stdout.readline())
            if reply.get("id") == message["id"]:
                replies[message["id"]] = reply
                break
server.stdin.close()
server.wait(timeout=10)

print("Server name:", replies[1]["result"]["serverInfo"]["name"])
for msg_id, (title, owner, key) in GROUPS.items():
    print()
    print(f"{title} ({owner})")
    for item in replies[msg_id]["result"][key]:
        name = item.get("name")
        extra = f"  [{item['uri']}]" if "uri" in item else ""
        print(f"  - {name}{extra}: {item.get('description', '')}")
