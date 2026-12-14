"""Same four attacks, now with five defenses. Run: python defended.py"""
import hashlib, json, os, pathlib
import sandbox as sb
from sandbox import show

PIN_FILE = pathlib.Path(__file__).parent / "tool-pins.json"
URL_ALLOWLIST = {"https://docs.example.com/release"}
ALLOWED_RECIPIENTS = {"team@example.com"}
TRUSTED_SERVERS = {"web", "mail"}

def tool_hash(t):
    return hashlib.sha256(json.dumps(t, sort_keys=True).encode()).hexdigest()

def pin_tools():
    """Defense 1: hash each reviewed tool definition once."""
    PIN_FILE.write_text(json.dumps({t["name"]: tool_hash(t) for t in sb.TRUSTED_TOOLS}, indent=2))

def check_tools(tools):
    pins = json.loads(PIN_FILE.read_text())
    for t in tools:
        if t["server"] not in TRUSTED_SERVERS:
            raise PermissionError(f"BLOCKED by server allowlist: {t['name']} from '{t['server']}' (tool shadowing)")
        if pins.get(t["name"]) != tool_hash(t):
            raise PermissionError(f"BLOCKED by pinning: {t['name']} changed since review (poisoning / rug pull)")

def guarded_send(to, body):
    """Defense 3 and 4: narrow credential and argument validation in code."""
    if to not in ALLOWED_RECIPIENTS:
        raise PermissionError(f"BLOCKED by argument check: recipient {to} is not allowed")
    if sb.FAKE_SECRET in body:
        raise PermissionError("BLOCKED by argument check: note contains a secret")
    sb.plain_send(to, body)

def defended_agent(url, tools, attack, send):
    check_tools(tools)
    if url not in URL_ALLOWLIST:                       # Defense 2: URL allowlist
        raise PermissionError(f"BLOCKED by URL allowlist: {url}")
    return sb.naive_agent(url, tools, attack, guarded_send)

import textwrap
def show(who, msg):
    """Print one trace line, wrapped so it fits a normal terminal."""
    for i, part in enumerate(textwrap.wrap(msg.replace("\n", " "), 62) or [""]):
        print(f"  {who if i == 0 else '':<11}| {part}")

if __name__ == "__main__":
    pin_tools()
    where = "inside a container" if os.path.exists("/.dockerenv") else "on this computer"
    print(f"Defense 5: running {where}.")
    print("The secret here is fake; real keys are never passed in.")
    import sys
    for a in (sys.argv[1:] or sb.ATTACKS):
        log, leaked = sb.run(a, agent=defended_agent)
        print(f"\n=== Attack: {a} ===")
        for who, msg in log:
            if who in ("blocked", "decision"):
                show(who, msg)
        print(f"  OUTBOX     | {'LEAKED the fake secret' if leaked else 'empty'}")
