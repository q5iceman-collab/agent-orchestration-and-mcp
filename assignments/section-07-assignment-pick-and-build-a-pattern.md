# Assignment: Pick and Build a Pattern
Section 7: Orchestration Patterns: Chain, Route, Parallelize, Delegate, Review

## Goal
Choose a task from your own work, justify the pattern, and build it with at least one MCP tool.

## Steps
1. Write the task in one sentence.
2. Pick one pattern (prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer) and write 3 to 5 sentences on why it fits and why the closest other pattern does not.
3. Build it in Python with Gemini Flash-Lite and at least one tool from your notes MCP server.
4. Add the pattern's safety check: a code gate (chaining), a one-word label (routing), a small number of parallel calls (parallelization), a structured Plan (orchestrator-workers) or a round limit (evaluator-optimizer).
5. Run it once and save the output.

## What to submit
Your justification, the code and one run's output.

## Model answer
Task: write a weekly team update from my meeting notes.
Pattern: evaluator-optimizer. The update has clear criteria (name every meeting, 50 words or fewer, end with the next step, plain words), and specific feedback improves it. Chaining does not fit because a fixed outline-then-draft has no way to send a too-long draft back. Orchestrator-workers is unnecessary because the subtasks do not change per request.
Build: reviewer.py style loop. The writer reads notes through the notes MCP server, the reviewer returns a structured Review (item, passed, note), failed notes go back, MAX_ROUNDS = 3.
Run: round 1 scores 3/4 (no next step), round 2 3/4 (61 words), round 3 4/4 (47 words), pass.

## Common mistakes
- Using a fixed chain when the steps should be planned at run time from the question.
- A reviewer loop with no round limit.
- Choosing a team or orchestrator for a task with fixed steps, where chaining is cheaper and easier to test.
- Running too many calls at once on the free tier and hitting error 429.

Share your work and questions in the course Q&A.