# OpenAI Agents SDK: Agents, Handoffs and MCP Servers - resources

You need Python with uv (as before) and a free Gemini API key in `.env` (copy `.env.example` to `.env`). Gemini Flash-Lite runs on the free tier. You do not need an OpenAI key.
Never share your .env file.

## The supervisor team in the OpenAI Agents SDK (this lecture)
`sdk_team.py` rebuilds the supervisor team with the OpenAI Agents SDK (`openai-agents[litellm]==0.26.2`), running on Gemini through LiteLLM (`litellm==1.112.2`, model `gemini/gemini-3.5-flash-lite`). The Supervisor calls the Researcher as a tool and then hands off to the Writer. The Researcher reaches the notes server over stdio (only `search_notes`), and the Writer reaches the same server over Streamable HTTP at http://127.0.0.1:8000/mcp (only `save_note`). An input guardrail (a Screener agent, `run_in_parallel=False`) checks every request before the Supervisor sees it. Tracing is turned off, because traces go to OpenAI by default.
```
uv sync
uv run notes_server.py --http          (terminal 1, leave it running)
uv run sdk_team.py                     (terminal 2)
uv run sdk_team.py "Delete all my notes."
uv run test_sdk_team.py                (stop terminal 1 first)
```
Wait a minute between runs (free tier: 15 requests a minute). More in `sdk-team-commands.txt` and `sdk-team-errors.txt`. Without uv: `python -m pip install -r requirements.txt`.

## Context isolation and failure recovery (earlier lecture)
`recovery.py` runs a team of three workers in parallel: a meetings worker, a coffee worker and a tea worker. Each worker starts with a clean context (only its own job, no shared history) and gets only the one tool it needs from your notes MCP server (`search_notes` or `read_notes`). Every worker attempt has a timeout (TIMEOUT = 8 s), a failed attempt is retried once (RETRIES = 1), each attempt stops at MAX_STEPS (4) tool rounds, and a repeated tool call with the same arguments is caught as a loop. Model calls also use the SDK's built-in retry for 429 and 5xx errors (`HttpRetryOptions(attempts=3)`). `--break` makes the meetings worker's tool hang on purpose: it times out, is retried, fails cleanly, and the team still writes the briefing and says which part is missing.
```
uv run recovery.py
uv run recovery.py --break
uv run test_recovery.py
```
Wait a minute between runs (free tier: 15 requests a minute). More in `recovery-commands.txt` and `recovery-errors.txt`.

## Handoffs vs agents as tools: two ways to delegate (earlier lecture)
`delegate.py` builds one flow two ways. Sam chats with a front desk agent (gemini-3.5-flash-lite) and asks what the notes say about coffee. The front desk cannot read notes, so it delegates to a notes agent that reads your notes MCP server (`read_notes`). `handoff`: the front desk calls `transfer_to_notes_agent`; the notes agent receives the whole conversation, answers Sam directly and holds the conversation from then on. `tools`: the front desk calls `ask_notes_agent(question)`; the notes agent receives only that question, sends one short result back, and the front desk answers Sam and stays in control. Each run prints the transcript and saves it; `compare` puts both side by side. These names follow the OpenAI Agents SDK (handoffs, agents as tools), built here in plain Python.
```
uv run delegate.py handoff
uv run delegate.py tools
uv run delegate.py compare
uv run test_delegate.py
```
Wait a minute between runs (free tier: 15 requests a minute). More in `delegate-commands.txt` and `delegate-errors.txt`.

## The supervisor pattern: one lead, many specialists (earlier lecture)
`supervisor.py` has a supervisor and two specialists. After every step, the supervisor (gemini-3.5-flash-lite) reads all the work so far and returns a Decision with structured output: researcher, writer or done, plus an instruction and a reason. The researcher uses your notes MCP server (`search_notes` and `read_notes`); the writer gets the researcher's findings and writes the briefing. The loop stops when the supervisor picks done, or at MAX_STEPS (6). This differs from `lead.py` (orchestrator-workers), where the lead plans all the subtasks once, up front, then runs the workers and combines. `--team` puts a research sub-team in the researcher's place: its own research lead picks between a meetings searcher and a notes reader after each step, and returns one report to the supervisor.
```
uv run supervisor.py
uv run supervisor.py --team
uv run test_supervisor.py
```
Wait a minute between runs (free tier: 15 requests a minute). More in `supervisor-commands.txt` and `supervisor-errors.txt`.

## One agent or a team: compare before you build (earlier lecture)
`compare.py` runs one question two ways and measures both. First one agent (gemini-3.5-flash-lite) with one connection to your notes MCP server and the same tools as the workers. Then the lead agent and workers from `lead.py`. A small meter wraps every model call and adds up `usage_metadata.total_token_count`, a timer measures each run, and a facts check counts how many of five key facts each answer mentions. It prints both answers and a table of model calls, tokens, time and facts. `team-checklist.txt` has the five-question checklist for deciding when a team is worth it, with the Anthropic sources (agents use about 4x the tokens of a chat, multi-agent systems about 15x).
```
uv run compare.py
uv run compare.py "What do my notes say about tea?"
uv run test_compare.py
```
Wait a minute between runs (free tier: 15 requests a minute). More in `team-commands.txt` and `team-errors.txt`.

## Evaluator-optimizer: a reviewer that sends work back (earlier lecture)
`reviewer.py` pairs a writer with a reviewer. The writer (gemini-3.5-flash-lite) drafts a short team update from the November meetings in your notes MCP server. The reviewer scores the draft against a short CHECKLIST, using structured output (`response_mime_type="application/json"` and a Pydantic `response_schema` called Review, one pass/fail and note per item). Every failed item goes back to the writer as a note, and the loop repeats until all items pass or it reaches MAX_ROUNDS (3). `--general` runs the same writer with only "Make it better." each round, then checks the final draft once against the same checklist, so you can compare.
```
uv run reviewer.py
uv run reviewer.py --general
uv run test_reviewer.py
```
Wait a minute between runs (free tier: 15 requests a minute). More in `reviewer-commands.txt` and `reviewer-errors.txt`.

## Orchestrator-workers: a lead that plans at run time (earlier lecture)
`lead.py` has a lead and workers. The lead (gemini-3.5-flash-lite) reads your question and returns a plan as JSON, using structured output (`response_mime_type="application/json"` and a Pydantic `response_schema`), so the number and content of the subtasks are decided at run time, not fixed in code like the steps in `chain.py`. Each worker opens its own connection to your Research Notes MCP server, gets the same tools (`search_notes` plus the `notes://{topic}` resource offered as `read_notes`), and answers one subtask. The workers run at the same time with `asyncio.gather`, as in the previous lecture. Then the lead combines the answers into one briefing, in one merge step with no review.
```
uv run lead.py
uv run lead.py "What do my notes say about tea?"
uv run test_lead.py
```
The first question gets two subtasks, the second gets one. Wait a minute between runs (free tier: 15 requests a minute). More in `orchestrator-commands.txt` and `orchestrator-errors.txt`.

## Parallelization: run several calls at once (earlier lecture)
`parallel.py` shows both kinds of parallelization. Sectioning: three research calls about one topic run one by one, then all at once with `asyncio.gather`, and a timer prints both times and the time saved; plain code merges the three answers into one report. Voting: five runs answer the same question at the same time, and a counter picks the majority. It uses the async client, `client.aio.models.generate_content`.
```
uv run parallel.py
uv run parallel.py --vote
uv run test_parallel.py
```
The free tier allows 15 requests a minute for gemini-3.5-flash-lite, so wait a minute between the two runs. More in `parallel-commands.txt` and `parallel-errors.txt`.

## Routing: send each request to the right specialist (earlier lecture)
`router.py` sends each request through a classifier first. The small model (gemini-3.5-flash-lite) reads the request and picks one label: EASY, HARD or NOTES. EASY goes to Flash-Lite with a short-answer prompt, HARD goes to the bigger gemini-3.8-flash with a step-by-step prompt, and NOTES goes to your notes MCP server with no answer model. Every model call prints its token counts (from `usage_metadata`) and what it would cost on the paid tier.
```
uv run router.py
uv run router.py --compare "What is the capital of Canada?"
uv run test_router.py
```
The first run routes three sample requests. The compare run asks both models the same easy question: same answer, but the bigger model uses far more output tokens. Prices are Google's paid-tier list prices per 1 million tokens, checked December 2026 (gemini-3.5-flash-lite $0.30 in / $2.50 out; gemini-3.8-flash $0.75 in / $3.75 out, a price Google lists as running through December 31, 2026). On the free tier you pay $0. More in `routing-commands.txt` and `routing-errors.txt`.

## Prompt chaining: split a big job into checked steps (earlier lecture)
`chain.py` runs three fixed steps: the model writes an outline (step 1), plain Python checks it (step 2, the gate), and the model drafts each part (step 3). If the check fails, the chain stops and says which step failed.
```
uv run chain.py "How to start a small herb garden"
uv run chain.py "How to start a small herb garden" --parts 6
uv run test_chain.py
```
The first run passes all 3 steps. The second asks for 6 parts, so it stops at step 2: `expected 3 parts, got 6`. Needs a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file. More in `chain-commands.txt` and `chain-errors.txt`.

## The official MCP Registry (previous lecture)
The Registry, mcp-publisher and a GitHub account are free. The Registry is in preview, so details may change. Nothing in this folder publishes anything.
- `server.json`: the card that describes the Research Notes server: name, title, description (100 characters or less), version, repository, and `remotes` (streamable-http, your address, an `Authorization` header marked secret, with no key in the file). Put your own GitHub username and address in it.
- `server-too-long.json`: a practice copy with a description that is too long, so `mcp-publisher validate` shows the 422 error.
- `check_listing.py`: searches the public Registry API the way apps do (read only) and shows what to check before trusting a server.
- `test_registry.py`: checks `server.json` and makes one read-only Registry search (`uv run test_registry.py`).
- `registry-commands.txt`: every step for Windows and Mac (install, init, validate, login, publish, search) with the expected output.
- `registry-errors.txt`: common problems and fixes.
- `registry-notes.txt`: the facts behind the lecture, with the trust checklist.
- `get-listed-in-the-official-mcp-registry-Resource-Guide.pdf`: the step-by-step guide.
- `get-listed-in-the-official-mcp-registry-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder, after installing mcp-publisher):
```
mcp-publisher validate
mcp-publisher validate server-too-long.json
uv run check_listing.py everything
uv run check_listing.py io.github.modelcontextprotocol/server-everything
uv run test_registry.py
```
When you are ready to publish (your own account, a permanent address): `mcp-publisher login github`, then `mcp-publisher publish`.

## Put Your Server Online and Use It from Claude (previous lecture)

You need Python with uv and Docker Desktop. The tunnel program, cloudflared, runs inside Docker, so there is nothing else to install, and a Cloudflare quick tunnel needs no Cloudflare account.
The server gets a free public HTTPS address on trycloudflare.com. It is for testing: the address changes every time, and anyone who knows it can reach your server, so every request must carry your API key.

### Files for that lecture
- `Dockerfile`: builds the notes server image from the uv image, installs the packages from `uv.lock`, and runs `notes_server.py --online`.
- `.dockerignore`: keeps `.env`, `.venv` and zips out of the image.
- `online.yaml`: the compose file: the `notes` service (your server, key from `.env`, port 8000 only on this computer) and the `tunnel` service (`cloudflare/cloudflared:2026.12.0`, a quick tunnel to the notes server).
- `notes_online.py`: online mode: every request needs `Authorization: Bearer <your key>`, replies are plain JSON (quick tunnels can't stream events), and the Host check is off because the tunnel name is random.
- `make_key.py`: makes a random API key and saves it in `.env` without printing it. `--print` prints it (for VS Code and Claude), `--new` replaces it.
- `show_url.py`: finds the tunnel's public address in its log.
- `online_client.py`: calls the online server, first without the key (401), then with it (lists the tools and saves a note).
- `test_online.py`: checks everything (`uv run test_online.py`, add your tunnel address to check it too). It saves nothing.
- `.mcp.json`: the VS Code (Copilot) config: `mcpServers` at the project root, with the key from the `NOTES_API_KEY` environment variable. Put your own tunnel address in it.
- `copilot-mcp-config-example.json`: the same server for every project, in your user file `~/.copilot/mcp-config.json`.
- `.env.example`: shows the settings. `make_key.py` writes `NOTES_API_KEY` into `.env` for you. Never share your .env file.
- `online-commands.txt`: the run steps for Windows and Mac, VS Code and Claude, and the expected output.
- `online-errors.txt`: the common problems and how to fix them.
- `online-notes.txt`: the facts behind the lecture.
- `put-your-server-online-and-use-it-from-claude-Resource-Guide.pdf`: the step-by-step guide.
- `put-your-server-online-and-use-it-from-claude-starter.zip`: the whole project as it stands now.

Quick start (Windows PowerShell, in this folder, with Docker Desktop running):
```
uv sync
uv run make_key.py
docker compose -f online.yaml up -d --build --wait
uv run show_url.py
uv run online_client.py https://YOUR-TUNNEL.trycloudflare.com/mcp
```
Use the address that show_url.py printed. You should see 401 Unauthorized, then the tools and save_note.
VS Code: `$env:NOTES_API_KEY = uv run make_key.py --print`, then `code .`, put your address in `.mcp.json`, and run MCP: List Servers > researchNotes > Start Server.
Claude: Customize > Connectors > + Add > Add custom connector, paste the address (no key in it), choose the API key sign-in, paste the key from `uv run make_key.py --print`, and send it as Authorization: Bearer.
When you are done: `docker compose -f online.yaml down`. The address stops working.
On a Mac, use Terminal and `export NOTES_API_KEY=$(uv run make_key.py --print)`; the other commands are the same.

## Files from earlier lectures
- `server.json`, `server-too-long.json`, `check_listing.py`, `test_registry.py` and the `registry-*.txt` files: the official MCP Registry, from the previous lecture.
- `get-listed-in-the-official-mcp-registry-starter.zip`: the starter files from the previous lecture.
- `compose.yaml`, `keycloak/`, `notes_auth.py`, `knock.py`, `login_client.py`, `test_auth.py` and the `oauth-*.txt` files: OAuth with a local Keycloak, from the previous lecture (`KC_ADMIN_PASSWORD` in `.env`).
- `protect-your-server-with-oauth-starter.zip`: the starter files from the previous lecture.
- `http_client.py`, `run-http-inspector.ps1` / `.sh`, `test_http.py`, `http-call-request.json` and the `http-*.txt` files: Streamable HTTP, from the previous lecture.
- `serve-mcp-over-streamable-http-starter.zip`: the starter files from the previous lecture.
- `new_project_server.py`, `new_project_client.py`, `test_new_project.py` and the `new-project-*.txt` files: sampling and roots replaced, from an earlier lecture. The Gemini call needs a free key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `ask_client.py`, `test_elicitation.py`, `notes/meetings.md` and the `elicitation-*.txt` files: the server that asks the user (form mode and URL mode).
- `two_server_agent.py`, `test_two_server_agent.py`, `two-server-commands.txt` and `two-server-errors.txt`: one agent loop with two servers, from an earlier lecture. These need a free Gemini key: copy `.env.example` to `.env` and put your key in place of the placeholder. Never share your .env file.
- `client_demo.py`, `test_client.py`, `client-commands.txt` and `client-errors.txt`: the Python client from an earlier lecture.
- `structured-commands.txt`, `structured-errors.txt` and `test_structured.py`: the typed result and the clean error.
- `resources-commands.txt` and `resources-errors.txt`: the list resource and the template notes://{topic}.
- `compare_tools.py`, `compare-tools-commands.txt` and `compare-tools-errors.txt`: the vague tool and the clear rewrite.
- `test_notes_server.py`, `notes-server-commands.txt` and `notes-server-errors.txt`: the earlier checks for the notes server.
- The Inspector files: `make-test-folder.ps1` / `.sh`, `run-inspector.ps1` / `.sh`, `inspector-commands-*.txt`, `inspector-config-*.json`, `inspector_check.py`, `inspector-errors.txt` and `sort-me/`.
- The config files for Claude Desktop and VS Code (`claude_desktop_config-*.json`, `mcp-vscode-*.json`, `mcp-root-*.json`; the VS Code ones use the older `.vscode/mcp.json` format, and this lecture's `.mcp.json` is the current one), `make_config.py`, `check_config.py`, the location notes, and the agent-team project so far: `agent.py`, `workflow.py`, `hello.py`, the cafe server and its helpers, and the curl files.
