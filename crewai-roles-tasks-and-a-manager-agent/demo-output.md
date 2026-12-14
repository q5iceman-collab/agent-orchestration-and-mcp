# Demo result

This is a readable excerpt from the successful live run using `gemini/gemini-3.5-flash-lite` and the local stdio MCP server.

```text
CrewAI live run | model=gemini/gemini-3.5-flash-lite | topic=MCP
MCP tools connected: search_notes

Manager: delegate_work_to_coworker
Research specialist task: search_notes(topic='MCP', start='2026-11-01', end='2026-11-30')
MCP server: hits=3

Tool output:
2026-11-02 - The team reviewed a shared MCP tool inventory.
2026-11-12 - The team added MCP permission checks before tool execution.
2026-11-23 - The team added MCP run monitoring and checkpoint recovery.

Final CrewAI briefing:
On 2026-11-02 and 2026-11-12, the team reviewed a shared MCP tool inventory and added MCP permission checks before tool execution. Subsequently, on 2026-11-23, the team added MCP run monitoring and checkpoint recovery.

Sample implementation size (nonblank, noncomment lines):
OpenAI Agents SDK: 78
LangGraph: 107
CrewAI: 69
These counts describe these sample files only; they are not a framework-wide ranking.
```

The dated notes are fictional teaching data. They are not claims about an actual organization.
