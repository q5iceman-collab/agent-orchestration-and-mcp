"""Checks for the registry lecture files. Run:  uv run test_registry.py
Local checks on server.json (no network), then one read-only search in the public MCP Registry.
It never signs in and never publishes."""
import json, re, sys
import httpx

ok = 0; bad = 0
def check(name, cond, hint=""):
    global ok, bad
    if cond: ok += 1; print("PASS", name)
    else: bad += 1; print("FAIL", name, ("- " + hint) if hint else "")

def rules(d):
    """The same basic rules the Registry checks (schema 2025-12-11)."""
    errs = []
    if not re.fullmatch(r"[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+", d.get("name", "")): errs.append("name")
    if not 1 <= len(d.get("description", "")) <= 100: errs.append("description longer than 100 characters")
    if not d.get("version") or re.search(r"[\^~<>*|]|\.x$| - ", d["version"]): errs.append("version")
    for r in d.get("remotes", []):
        if r.get("type") not in ("streamable-http", "sse") or not r.get("url", "").startswith("https://"): errs.append("remote")
        for h in r.get("headers", []):
            if h.get("isSecret") and "value" in h: errs.append("secret value written in the file")
    if not d.get("remotes") and not d.get("packages"): errs.append("no remotes or packages")
    return errs

d = json.load(open("server.json", encoding="utf-8"))
check("server.json is valid JSON with a $schema", "$schema" in d and "2025-12-11" in d["$schema"])
check("server.json follows the basic rules", rules(d) == [], ", ".join(rules(d)))
check("name uses a GitHub namespace", d["name"].startswith("io.github."))
check("remote uses streamable-http", d["remotes"][0]["type"] == "streamable-http")
check("Authorization header is secret, with no key in the file",
      any(h["name"] == "Authorization" and h.get("isSecret") and "value" not in h for h in d["remotes"][0]["headers"]))
check("no quick tunnel address in server.json", "trycloudflare.com" not in json.dumps(d), "use a permanent address")
t = json.load(open("server-too-long.json", encoding="utf-8"))
check("server-too-long.json breaks the 100-character rule", "description longer than 100 characters" in rules(t))
if "your-username" in d["name"]:
    print("NOTE  server.json still says your-username: put your own GitHub username there before you publish.")

try:
    r = httpx.get("https://registry.modelcontextprotocol.io/v0.1/servers",
                  params={"search": "io.github.modelcontextprotocol/server-everything", "version": "latest"}, timeout=30)
    names = [s["server"]["name"] for s in r.json()["servers"]]
    check("Registry API search answers (read only)", r.status_code == 200 and "io.github.modelcontextprotocol/server-everything" in names)
except httpx.HTTPError as e:
    check("Registry API search answers (read only)", False, f"no internet? {e}")

print(f"\n{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
