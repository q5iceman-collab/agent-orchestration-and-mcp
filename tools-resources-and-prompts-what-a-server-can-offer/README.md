# Tools, Resources and Prompts: What a Server Can Offer

Ask a small cafe server what it offers, and see its one tool, one resource and one prompt. Type the messages yourself, or let a small script ask for you.

Open the Resource Guide PDF and follow it step by step. Commands are written for Windows first.

## Files in this folder

- `tools-resources-and-prompts-what-a-server-can-offer-Resource-Guide.pdf` — the step-by-step guide (Windows first). It explains tools, resources and prompts, the five messages to send, what each answer means, and the easy helper option.
- `tools-resources-and-prompts-what-a-server-can-offer-starter.zip` — a zip of the project folder at the end of this lecture, with the MCP library already added.
- `cafe_server.py` — the tiny example server for a cafe. It offers one tool (`place_order`), one resource (the menu) and one prompt (`pick_a_drink`).
- `cafe-messages.txt` — the five messages typed in the demo, one per line.
- `list_offers.py` — a helper that starts the cafe server, sends those five messages and prints what it offers in plain words.
- `agent.py`, `workflow.py`, `hello.py`, `talk_to_server.py` and `mcp-messages.txt` — files from earlier lectures, carried forward in the project.
- `.env.example` — a blank key template. Copy it to `.env` and paste your own key there. Never share `.env`. This lecture needs no key.
- `pyproject.toml`, `uv.lock`, `.python-version`, `.gitignore`, and `src/agent_team/__init__.py` — the course project files.
