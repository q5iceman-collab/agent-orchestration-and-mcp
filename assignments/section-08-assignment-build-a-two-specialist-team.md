# Assignment: Build a Two-Specialist Team
Section 8: Multi-Agent Teams: Supervisors, Handoffs and Shared Memory

## Goal
Build a supervisor with two specialists that share findings through the workspace server and survive one forced failure.

## Steps
1. Start from supervisor.py: a supervisor that returns a structured Decision (researcher, writer or done) with MAX_STEPS.
2. Give the researcher only the notes and workspace tools it needs to save findings; give the writer only the tools to read findings and save a draft.
3. Wrap each specialist call in a timeout, one retry and a step limit, as in recovery.py.
4. Force one failure (for example, point the researcher at a tool that hangs, or raise an error on its first attempt) and run again.

## What to submit
The run log showing each supervisor decision, the saved finding and draft in the workspace, and the forced failure being retried or reported while the team finishes.

## Model answer
Model log (shape):
```
step 1: supervisor -> researcher (no research yet)
researcher: saved finding 'November: 3 meetings ...' to workspace
step 2: supervisor -> writer (findings ready)
writer: read 1 finding, saved draft
step 3: supervisor -> done
forced failure run: researcher timed out after 8 s, retry 1 ... failed cleanly
supervisor -> writer with partial findings; draft notes what is missing
```

## Common mistakes
- Giving every worker every tool.
- No stop rule on the supervisor (no done option and no MAX_STEPS).
- No shared place for findings, so the writer gets the researcher's full chat or nothing.
- Letting one failed worker crash the whole run instead of failing cleanly.

Share your work and questions in the course Q&A.