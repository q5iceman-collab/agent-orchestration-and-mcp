"""Look up MCP servers in the official MCP Registry (read only) and show what to check before trusting one.

  uv run check_listing.py everything                                        # names that contain "everything"
  uv run check_listing.py io.github.modelcontextprotocol/server-everything  # one server, in detail

It only reads the public Registry API. It never signs in and never publishes anything."""
import sys
from datetime import datetime
import httpx

API = "https://registry.modelcontextprotocol.io/v0.1/servers"
OFFICIAL = "io.modelcontextprotocol.registry/official"


def owner_of(name):
    """The namespace is the part before the slash. io.github.NAME means the GitHub account NAME."""
    ns = name.split("/")[0]
    if ns.startswith("io.github."):
        return ns, "GitHub account " + ns[len("io.github."):]
    domain = ".".join(reversed(ns.split(".")))
    return ns, "domain " + domain


def fetch(search):
    params = {"search": search, "version": "latest", "limit": 100}
    print(f"GET {API}?search={search}&version=latest\n")
    r = httpx.get(API, params=params, timeout=30)
    r.raise_for_status()
    return r.json()["servers"]


def show_list(term, servers):
    names = sorted(s["server"]["name"] for s in servers)
    print(f'{len(names)} servers have "{term}" in their name:')
    for n in names:
        print("  " + n)
    print("\nSame word, different owners. The part before the slash tells you who published it.")


def show_one(s):
    v, m = s["server"], s["_meta"].get(OFFICIAL, {})
    ns, owner = owner_of(v["name"])
    repo = (v.get("repository") or {}).get("url", "")
    print(f"name        {v['name']}")
    print(f"namespace   {ns}  ->  {owner}")
    print(f"version     {v['version']}   latest: {'yes' if m.get('isLatest') else 'no'}")
    print(f"status      {m.get('status', '?')}")
    if m.get("publishedAt"):
        print(f"published   {datetime.fromisoformat(m['publishedAt'].replace('Z', '+00:00')):%Y-%m-%d}")
    if repo:
        same = ns.startswith("io.github.") and f"github.com/{ns[len('io.github.'):]}/".lower() in (repo + "/").lower()
        print(f"repository  {repo}" + ("   (same owner)" if same else "   (check the owner)"))
    else:
        print("repository  none listed   (check carefully)")
    secrets = []
    for p in v.get("packages", []):
        print(f"runs from   {p['registryType']} package {p['identifier']} {p.get('version', '')}".rstrip())
        secrets += [e["name"] for e in p.get("environmentVariables", []) if e.get("isSecret")]
    for r in v.get("remotes", []):
        print(f"connects to {r['url']}   (the Registry does not check who owns this address)")
        secrets += [h["name"] for h in r.get("headers", []) if h.get("isSecret")]
    print(f"secrets     {', '.join(secrets) if secrets else 'none asked'}")
    print("\nThe Registry checked the namespace only. Read the code before you trust it.")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    term = sys.argv[1].strip()
    servers = fetch(term)
    exact = [s for s in servers if s["server"]["name"] == term]
    if exact:
        show_one(exact[0])
    elif servers:
        show_list(term, servers)
    else:
        print("No servers found. Searches need at least 3 characters.")


if __name__ == "__main__":
    main()
