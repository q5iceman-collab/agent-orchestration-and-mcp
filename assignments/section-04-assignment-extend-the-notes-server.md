# Assignment: Extend the Notes Server
Section 4: Build Your First MCP Server in Python

## Goal
Add one tool, one resource template and one prompt to the Research Notes server and show each working in the Inspector.

## Steps
1. Open notes_server.py (MCPServer from the official Python SDK v2).
2. Add a tool that acts, with type hints and a docstring that says when to use it.
3. Add a resource template with a {blank} in its address that reads data and changes nothing.
4. Add a prompt with at least one argument.
5. Start the Inspector with uv run notes_server.py and test each item in the Tools, Resources and Prompts tabs.

## What to submit
Your code for the three additions and three Inspector screenshots (tool result, template read, prompt result).

## Model answer
```python
@server.tool()
def delete_last_note(topic: str) -> str:
    """Remove the most recent note saved under a topic. Use when the user asks to undo or delete their last note."""
    file = topic_file(topic)
    if not file.exists():
        raise ToolError(f"There are no notes for {topic}. Check the topic name with notes://list, then try again.")
    lines = file.read_text(encoding="utf-8").splitlines()
    file.write_text("\n".join(lines[:-1]) + ("\n" if len(lines) > 1 else ""), encoding="utf-8")
    return f"Removed the last note from notes/{file.name}."

@server.resource("notes://{topic}/count", description="How many notes are saved for one topic.")
def count_notes(topic: str) -> str:
    return str(note_count(topic_file(topic)))

@server.prompt(name="quiz-me")
def quiz_me(topic: str, questions: int = 3) -> str:
    """Write a short quiz from the saved notes for one topic."""
    return f"Write {questions} quiz questions from my notes about {topic}.\n\nNotes:\n{saved_notes(topic)}"
```
Inspector checks: delete_last_note with topic coffee returns the message; notes://coffee/count returns a number; quiz-me with topic tea and questions 2 returns the finished request with the tea notes inside.

## Common mistakes
- A vague tool description ("does stuff"), so the model does not know when to use it.
- Putting an action (delete, save) in a resource; resources only read.
- Leaving off type hints, so the schema is empty or every input is plain text.
- Raising an error with no next step instead of a ToolError that tells the model how to recover.

Share your work and questions in the course Q&A.