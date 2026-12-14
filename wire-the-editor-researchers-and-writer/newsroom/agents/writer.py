"""Draft from findings and retain source citations."""
from agents.toolbox import Toolbox, run_agent

SYSTEM = (
    "You are the newsroom writer. Write a short Markdown briefing using only the findings. "
    "Mark each claim with its finding number, like [1]. Never put note IDs in the text. End with a '## Sources' list that gives "
    "each number with its exact source URL. Save it with save_draft, using the draft_id "
    "and every note ID you were given. Then reply with one short line.")


async def write(topic, findings, draft_id):
    """The writer gets the researchers' notes and saves one cited draft in the workspace."""
    print(f"Writer starts with {len(findings)} findings")
    listing = "\n".join(f"[{n}] note ID {f['id']}: {f['content']} (source: {f['source_url']})"
                        for n, f in enumerate(findings, 1))
    async with Toolbox("writer") as box:
        task = f"Topic: {topic}\ndraft_id: {draft_id}\nFindings:\n{listing}"
        await run_agent(box, SYSTEM, task, "Writer")
    if not box.saved_drafts:
        raise RuntimeError("The writer did not save a draft")
    return box.saved_drafts[-1]
