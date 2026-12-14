# Assignment: Add a Second Tool
Section 1: Start Here: Setup, Your First Agent and the Case for MCP

## Goal
Give your tool-calling agent a second Python function and show that Gemini picks the correct tool for each question.

## Steps
1. Open agent.py from this section's project (the loop with get_note).
2. Add a second plain Python function with type hints and a one-line docstring, for example get_weekday(date: str) -> str that returns the weekday for a date written as YYYY-MM-DD.
3. Add the new function to tools=[...] in GenerateContentConfig, next to get_note.
4. Change the line that runs the tool so it looks up the function by call.name instead of always calling get_note.
5. Run three questions: one that needs get_note, one that needs the new tool, and one that needs no tool (for example "Say hello in five words").

## What to submit
Paste the terminal output of the three runs (tool calls, token counts and answers) and the code of your second function. Do not paste your .env file or API key.

## Model answer
```python
from datetime import date

def get_weekday(day: str) -> str:
    """Return the weekday name for a date written as YYYY-MM-DD."""
    return date.fromisoformat(day).strftime("%A")

TOOLS = {"get_note": get_note, "get_weekday": get_weekday}

config = types.GenerateContentConfig(
    tools=[get_note, get_weekday],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

# inside the loop, replace result = get_note(**call.args) with:
result = TOOLS[call.name](**call.args)
```

Expected runs (token numbers will differ):
- "What does my launch note say?" -> tool call: get_note {'topic': 'launch'} -> answer quotes the launch note.
- "What weekday is 2027-03-14?" -> tool call: get_weekday {'day': '2027-03-14'} -> "Sunday".
- "Say hello in five words" -> no tool call, direct answer.

Each run prints tokens used per call. The call after a tool result uses more tokens because it carries the result.

## Common mistakes
- Leaving off type hints or the docstring, so Gemini gets an empty or vague schema and never calls the new tool.
- Keeping result = get_note(**call.args), so every tool request runs get_note and fails or answers wrongly.
- Describing both tools so vaguely that the model calls both tools for every question.
- Pasting the API key into agent.py instead of loading it from .env.

Share your work and questions in the course Q&A.