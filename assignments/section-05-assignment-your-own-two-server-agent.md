# Assignment: Your Own Two-Server Agent
Section 5: Drive MCP Servers from Your Own Python Agent

## Goal
Build an agent that answers one question using tools from two MCP servers and routes each call to the right one.

## Steps
1. Start from two_server_agent.py: connect to the Research Notes server (uv run notes_server.py) and the filesystem server (npx).
2. Prefix each tool name with its server (notes_, files_) when converting MCP tools to Gemini functions, and keep a routes dictionary from the prefixed name to (server, real name).
3. In the loop, look up each function call in routes and call the real tool on that server.
4. Ask one question that needs both servers, for example "List the files in my test folder and save a note about them under the topic files."

## What to submit
The full run log (tools loaded with prefixes, each tool call and the final answer).

## Model answer
Model run log (shape; counts depend on your folder):
```
loaded 1 tool from notes, 16 tools from files
tool call: files_list_directory {'path': '.../sort-me'} -> files server
tool call: notes_save_note {'topic': 'files', 'text': 'Seven files: ...'} -> notes server
answer: There are seven files ... I saved a note under the topic files.
```
Routing core:
```python
routes = {}
for prefix, session in (("notes", notes), ("files", files)):
    for tool in (await session.list_tools()).tools:
        routes[f"{prefix}_{tool.name}"] = (session, tool.name)
...
session, real_name = routes[call.name]
result = await session.call_tool(real_name, dict(call.args))
```

## Common mistakes
- Two tools with the same name and no prefix, so one overwrites the other.
- Sending every call to the first server instead of looking up the route.
- Putting a secret in an elicitation form; secrets must use URL mode.
- Using deprecated sampling or roots in new code instead of a direct model call and a folder parameter.

Share your work and questions in the course Q&A.