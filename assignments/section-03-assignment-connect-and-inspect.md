# Assignment: Connect and Inspect
Section 3: Use MCP Before You Build It

## Goal
Connect one ready-made server to Claude Desktop and VS Code, then call one of its tools by hand in the MCP Inspector.

## Steps
1. Create a test folder with a few files.
2. Add the official filesystem server to claude_desktop_config.json under mcpServers, with your test folder path. Quit Claude Desktop fully (File, then Exit), reopen it and check for Running in Settings.
3. In a VS Code project, create .vscode/mcp.json with the same server under servers, adding "type": "stdio". Ask Copilot in Agent mode to list the files and choose Allow once.
4. Start the Inspector: npx -y @modelcontextprotocol/inspector followed by the command that starts the server. Connect, open Tools, run list_directory with your folder path.

## What to submit
One screenshot of a successful Inspector tool call showing the result, plus both config snippets (with your own folder path).

## Model answer
Claude Desktop (claude_desktop_config.json):
```json
{"mcpServers": {"filesystem": {"command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\you\\sort-me"]}}}
```
VS Code (.vscode/mcp.json):
```json
{"servers": {"filesystem": {"type": "stdio", "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\you\\sort-me"]}}}
```
Inspector: green connected dot, Tools tab, list_directory with path C:\Users\you\sort-me, Execute Tool. The result lists the files in the folder and the log on the right records the request and reply.

## Common mistakes
- A broken folder path (one wrong letter); the log says the folder does not exist.
- Editing the wrong config file, or using mcpServers in .vscode/mcp.json (that file uses servers plus type).
- Closing the Claude window instead of quitting, so the new config is never read.
- Submitting a screenshot of a failed call (an error or an empty tool list).

Share your work and questions in the course Q&A.