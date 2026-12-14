# Assignment: Framework Face-Off
Section 9: Same Team, Different Frameworks

## Goal
Port your two-specialist team to one framework and compare it with the plain Python version.

## Steps
1. Pick one framework from this section: OpenAI Agents SDK (via LiteLLM), LangGraph, CrewAI or Google ADK.
2. Load your MCP tools the framework's way and keep the same two roles and the same question.
3. Run it once with Gemini Flash-Lite.
4. Write five lines: what got easier, what got harder, how the framework loads MCP tools, how it expresses delegation, and which project you would use it for.

## What to submit
Your code, one run's output and your five lines.

## Model answer
Framework: LangGraph.
1. Easier: the route is visible as nodes and edges, and resuming a stopped run with the same thread ID and a SQLite checkpointer needed no code of my own.
2. Harder: state has to be declared up front, and the MCP adapter is marked beta, so versions must be pinned.
3. MCP tools: loaded through the LangChain MCP adapters, which discover tools with list tools.
4. Delegation: a supervisor node picks the next node; interrupt pauses for review.
5. Use it for long runs that need pause, review and resume.

## Common mistakes
- Picking a framework for a feature it does not have (check current docs first).
- Leaving the Agents SDK's default tracing on, which sends traces to OpenAI.
- Giving the writer the MCP tool too, instead of passing the research result as context.
- Not pinning package versions, so the example breaks after an update.

Share your work and questions in the course Q&A.