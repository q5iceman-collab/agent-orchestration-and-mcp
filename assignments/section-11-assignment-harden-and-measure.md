# Assignment: Harden and Measure
Section 11: Ship It Safely: Security, Tracing, Evals and Cost

## Goal
Add tool pinning, tracing and a five-question eval to your team, and report tokens and seconds per run.

## Steps
1. Pinning: compute a SHA-256 digest of each approved tool definition, store it outside the server, and block any tool whose digest changes.
2. Tracing: start Jaeger in Docker, export OpenTelemetry spans from the host and from your MCP server, and pass trace context with each request so server spans join the same trace.
3. Eval: write five questions, each with an expected fact; score with a code check and a Gemini judge (0, 1 or 2).
4. Run the team once, record total tokens from usage metadata and elapsed seconds from the root span.

## What to submit
A screenshot of one trace that includes an MCP server span, your eval scores, and a line with tokens and seconds for the run. Also show that a changed tool definition is blocked.

## Model answer
Model report (shape):
- Pinning: changing one word in a tool description gives a new digest; the host prints "blocked: definition changed" and the model never sees the tool. This stops a rug pull. Narrow credentials stop a poisoned or injected reader from using write access, and the URL allowlist rejects attacker hosts before any request.
- Trace: root span newsroom run; children researcher, writer, MCP client spans, and a source read span from the server process.
- Eval: 5 questions, code checks 4/5, judge 9/10; the failing case is listed with the judge's reason.
- Cost: 1,180 tokens, 4.2 s per run (example numbers; yours will differ).

## Common mistakes
- No tool pinning, or storing the hash inside the server it protects.
- Traces that miss MCP server steps because trace context was not passed.
- An eval with no expected facts, or changing the questions between versions.
- Adding up every span bar instead of reading the root span.

Share your work and questions in the course Q&A.