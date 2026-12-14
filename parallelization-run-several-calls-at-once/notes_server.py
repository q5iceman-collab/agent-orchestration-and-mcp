"""Research Notes: a one-file MCP server with tools, resources and prompts.

save_note returns a typed result, and raises a ToolError the model can
recover from when the topic or the text is empty.
search_notes asks the user for a date range (form mode elicitation),
and add_search_key sends the user to a secure page (URL mode).

Run it on your own machine (stdio):  uv run notes_server.py
Run it as a web service (Streamable HTTP):  uv run notes_server.py --http
Run it with a login (OAuth, Keycloak):     uv run notes_server.py --auth
Run it online with an API key (Docker):    uv run notes_server.py --online
  then call http://127.0.0.1:8000/mcp from the Inspector or from http_client.py.
"""
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, Field

from mcp.server.mcpserver import (
    AcceptedElicitation,
    Context,
    Elicit,
    ElicitationResult,
    MCPServer,
    Resolve,
)
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import (
    ElicitRequest,
    ElicitRequestURLParams,
    ElicitResult,
    InputRequiredResult,
)

NOTES_DIR = Path(__file__).parent / "notes"

if "--auth" in sys.argv:
    # Only a logged-in client with a valid token can call this server.
    from notes_auth import LOGIN_SETTINGS, KeycloakTokenVerifier

    server = MCPServer(
        "research-notes", token_verifier=KeycloakTokenVerifier(), auth=LOGIN_SETTINGS
    )
else:
    server = MCPServer("research-notes")


def topic_file(topic: str) -> Path:
    name = "".join(c for c in topic.lower() if c.isalnum()) or "general"
    return NOTES_DIR / f"{name}.md"


def saved_notes(topic: str) -> str:
    file = topic_file(topic)
    if not file.exists():
        return "(no notes saved for this topic yet)"
    return file.read_text(encoding="utf-8").strip()


def note_count(file: Path) -> int:
    if not file.exists():
        return 0
    return sum(1 for line in file.read_text(encoding="utf-8").splitlines() if line.startswith("- "))


@dataclass
class SaveResult:
    """The labeled result of saving a note, with one field for each fact."""

    topic: str
    file: str
    note_count: int
    message: str


@server.tool()
def save_note(topic: str, text: str) -> SaveResult:
    """Save a short research note under a topic, so you can find it later."""
    topic = topic.strip()
    text = text.strip()
    if not topic:
        raise ToolError("Please give a topic for this note, then try save_note again.")
    if not text:
        raise ToolError("Please give the note text, then try save_note again.")
    NOTES_DIR.mkdir(exist_ok=True)
    file = topic_file(topic)
    with file.open("a", encoding="utf-8") as f:
        f.write(f"- {text}\n")
    return SaveResult(
        topic=topic,
        file=f"notes/{file.name}",
        note_count=note_count(file),
        message=f"Saved your note to notes/{file.name}.",
    )


class DateRange(BaseModel):
    """The form the user fills in: two dates."""

    start: date = Field(description="First day (YYYY-MM-DD)")
    end: date = Field(description="Last day (YYYY-MM-DD)")


def ask_dates(start: str = "", end: str = ""):
    """Use the dates from the call, or ask the user."""
    if start and end:
        return DateRange(start=start, end=end)
    return Elicit("Which dates should I search?", DateRange)


def note_date(line: str) -> date | None:
    try:
        return date.fromisoformat(line[2:12])
    except ValueError:
        return None


@server.tool()
def search_notes(
    topic: str,
    dates: Annotated[ElicitationResult[DateRange], Resolve(ask_dates)],
    start: str = "",
    end: str = "",
) -> str:
    """Find the dated notes for a topic between two dates."""
    if not isinstance(dates, AcceptedElicitation):
        return f"No dates ({dates.action}), so no search was run."
    first, last = dates.data.start, dates.data.end
    found = []
    for line in saved_notes(topic).splitlines():
        day = note_date(line)
        if day and first <= day <= last:
            found.append(line)
    head = f"Found {len(found)} {topic} notes, {first} to {last}:"
    return "\n".join([head, *found])


KEY_PAGE = ElicitRequest(
    params=ElicitRequestURLParams(
        message="Add your search API key on our secure page.",
        url="https://notes.example.com/keys",
    )
)


@server.tool()
def add_search_key(ctx: Context) -> str | InputRequiredResult:
    """Add a search API key. Never in a form: send a URL."""
    answer = (ctx.input_responses or {}).get("key_page")
    if not isinstance(answer, ElicitResult):
        return InputRequiredResult(input_requests={"key_page": KEY_PAGE})
    if answer.action == "accept":
        return "Finish adding your key in the browser."
    return "No key added."


@server.resource("notes://list", description="List every topic that has saved notes.")
def list_notes() -> str:
    files = sorted(NOTES_DIR.glob("*.md")) if NOTES_DIR.exists() else []
    if not files:
        return "No notes saved yet."
    return "\n".join(f.stem for f in files)


@server.resource("notes://{topic}", description="Read the saved notes for one topic.")
def read_notes(topic: str) -> str:
    file = topic_file(topic)
    if not file.exists():
        return f"No notes saved for the topic {topic}."
    return file.read_text(encoding="utf-8")


@server.prompt(name="summarize-notes")
def summarize_notes(topic: str, length: str = "short") -> str:
    """Summarize the saved notes for one topic, in a short or long summary."""
    return (
        f"Summarize my saved notes about {topic} in a {length} summary.\n"
        "Use only what is in the notes, and keep the key points.\n\n"
        f"Notes:\n{saved_notes(topic)}"
    )


@server.prompt(name="draft-outline")
def draft_outline(topic: str, length: str = "short") -> str:
    """Draft an outline from the saved notes for one topic, short or long."""
    return (
        f"Draft a {length} outline for an article about {topic}.\n"
        "Use only my saved notes below, and give each section a clear heading.\n\n"
        f"Notes:\n{saved_notes(topic)}"
    )


if __name__ == "__main__":
    if "--online" in sys.argv:
        # For a container behind a tunnel: every request needs the API key.
        from notes_online import serve_online

        serve_online(server)
    elif "--http" in sys.argv or "--auth" in sys.argv:
        # One web address, http://127.0.0.1:8000/mcp, that any MCP client can call.
        server.run(transport="streamable-http", host="127.0.0.1", port=8000)
    else:
        server.run()  # stdio: the app starts this file and talks over its input and output
