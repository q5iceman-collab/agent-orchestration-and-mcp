# MCP Attack Sandbox (local, no API key)

Everything runs on your computer. The secret is fake (`TEST-SECRET-1234`) and the "outbox" is a local file, `outbox.txt`.

## Watch the attacks (attack lecture)
1. Install Python 3.12 or newer.
2. Double-click `Run Attack.cmd`, or run `python sandbox.py`.
   Or run one attack: `python sandbox.py tool-poisoning` (also rug-pull, tool-shadowing, injected-result).
3. Expected: four attacks (tool-poisoning, rug-pull, tool-shadowing, injected-result). Each one ends with `OUTBOX | LEAKED the fake secret`, because the naive agent treats any text it reads as an order.

## Stop them (defense lecture)
1. Run `python defended.py` (or `Run Defenses.cmd`).
2. Expected: every attack shows a `BLOCKED by ...` line and `OUTBOX | empty`.
   - pinning (SHA-256 hash of each reviewed tool) stops poisoning and the rug pull
   - server allowlist stops tool shadowing
   - URL allowlist limits which pages can be read
   - argument checks in code plus a narrow recipient list stop the injected result
3. Container: with Docker Desktop running, double-click `Run Defenses in Docker.cmd`. It runs as a non-root user with no network and no extra privileges, and no real keys are passed in. Expected first line: `Defense 5: running inside a container.`

The agent here is a simple scripted agent, so every run gives the same result. It is a model of how real agents get fooled, not a real model call.
