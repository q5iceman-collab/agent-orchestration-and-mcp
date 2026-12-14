from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

server = MCPServer(
    "shared-workspace",
    instructions="Share approved project findings and drafts. Each process has one fixed role.",
)
ROLE = os.environ.get("WORKSPACE_ROLE", "reviewer").casefold()
ROOT = Path(os.environ.get("WORKSPACE_DIR", Path(__file__).parent / "workspace")).resolve()
ROOT.mkdir(parents=True, exist_ok=True)
FINDINGS = ROOT / "findings.json"
DRAFT = ROOT / "draft.json"
ACTIVITY = ROOT / "activity.jsonl"
TOPIC_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _-]{0,59}$")

def _read_json(path: Path, fallback):
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))

def _write_json(path: Path, value) -> None:
    if path.resolve().parent != ROOT:
        raise ToolError("This action is limited to the shared workspace folder.")
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(path)

def _log(action: str, status: str) -> None:
    # The audit trail stores event metadata only, never user content or keys.
    row = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "role": ROLE, "action": action, "status": status}
    with ACTIVITY.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")

def _check_role(allowed: set[str]) -> None:
    if ROLE not in allowed:
        _log("denied_tool_call", "denied")
        raise ToolError("This role does not have access to that action.")

def list_findings(topic: str = "") -> str:
    """Read saved project findings, optionally filtered by topic."""
    _check_role({"researcher", "writer", "reviewer"})
    rows = _read_json(FINDINGS, [])
    if topic.strip():
        rows = [item for item in rows if item["topic"].casefold() == topic.strip().casefold()]
    _log("list_findings", "ok")
    return json.dumps(rows, ensure_ascii=False)

def save_finding(topic: str, finding: str, source_title: str, source_url: str) -> str:
    """Save a concise, sourced research finding to the project workspace."""
    _check_role({"researcher"})
    topic, finding, source_title, source_url = (x.strip() for x in (topic, finding, source_title, source_url))
    if not TOPIC_RE.fullmatch(topic) or not 12 <= len(finding) <= 700 or not source_title or len(source_title) > 160:
        _log("save_finding", "invalid_input")
        raise ToolError("Use a short topic, a 12–700 character finding, and a source title.")
    parsed = urlparse(source_url)
    if parsed.scheme != "https" or not parsed.netloc or len(source_url) > 500:
        _log("save_finding", "invalid_source")
        raise ToolError("Use a complete HTTPS source link.")
    rows = _read_json(FINDINGS, [])
    record = {"topic": topic, "finding": finding, "source_title": source_title,
              "source_url": source_url, "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    rows.append(record)
    _write_json(FINDINGS, rows)
    _log("save_finding", "ok")
    return "Saved one source-backed finding to the shared workspace."

def save_draft(title: str, body: str) -> str:
    """Save the writer's draft in the shared workspace."""
    _check_role({"writer"})
    title, body = title.strip(), body.strip()
    if not title or len(title) > 120 or not 20 <= len(body) <= 2400:
        _log("save_draft", "invalid_input")
        raise ToolError("Use a title up to 120 characters and a draft of 20–2400 characters.")
    _write_json(DRAFT, {"title": title, "body": body, "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    _log("save_draft", "ok")
    return "Saved the draft to the shared workspace."

def read_draft() -> str:
    """Read the current shared draft."""
    _check_role({"writer", "reviewer"})
    data = _read_json(DRAFT, {})
    _log("read_draft", "ok" if data else "empty")
    return json.dumps(data, ensure_ascii=False)

def read_activity(limit: int = 10) -> str:
    """Review recent tool activity without exposing source or draft text."""
    _check_role({"reviewer"})
    if not 1 <= limit <= 25:
        raise ToolError("Choose between 1 and 25 activity entries.")
    rows = []
    if ACTIVITY.exists():
        for line in ACTIVITY.read_text(encoding="utf-8").splitlines()[-limit:]:
            if line.strip():
                rows.append(json.loads(line))
    _log("read_activity", "ok")
    return json.dumps(rows, ensure_ascii=False)

# Register only the tools this process's role is allowed to see.
if ROLE == "researcher":
    server.tool()(save_finding)
    server.tool()(list_findings)
elif ROLE == "writer":
    server.tool()(list_findings)
    server.tool()(save_draft)
    server.tool()(read_draft)
elif ROLE == "reviewer":
    server.tool()(list_findings)
    server.tool()(read_draft)
    server.tool()(read_activity)
else:
    raise RuntimeError("WORKSPACE_ROLE must be researcher, writer, or reviewer")

if __name__ == "__main__":
    server.run()
