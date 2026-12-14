# Agent Orchestration and MCP

This is the companion code and step-by-step guides for the Udemy course **Demystify AI Agent Orchestration & MCP (Built in Python)**.

If you are taking the course, this is the folder of files that sits next to the videos. The videos stay on Udemy. Everything you need to follow along, run the demos, and recreate what you see on screen lives here.

## What you will build

You will build a team of AI agents that can use tools and talk to outside systems through MCP, the Model Context Protocol. The code uses Python, the uv package manager, and Google's Gemini model on the free tier.

You do not need to know MCP already. Each lecture adds one idea, then lets you try it.

## What you need

- A computer running Windows, macOS, or Linux
- Python, installed with uv (the setup lecture walks you through this)
- A free Google account, so you can create a Gemini API key

The setup lecture's guide shows every step, with Windows first.

## How to use this repo

1. Open the folder for the lecture you are watching. The list below is in course order.
2. Open the Resource Guide PDF in that folder.
3. Follow the guide step by step. Commands are written for Windows first, then macOS and Linux where they differ.

You can also download the whole repo as a zip from the green **Code** button, then open one lecture folder at a time.

Some lectures also include a starter zip of the project as it stands at the end of that lecture. Unzip that into its own folder if you want a ready-made copy to run and test.

When a lecture uses a Gemini key, copy `.env.example` to a new file named `.env` and put your own key in `.env`. Leave `.env.example` as it is.

## Lectures

1. [Welcome: What This Course Is About](welcome-what-this-course-is-about/) — a plain welcome and an overview of the path ahead. Slides only; start with the guide in the folder.
2. [What You Will Be Able to Do, Section by Section](what-you-will-be-able-to-do-section-by-section/) — the skill each section gives you. Slides only.
3. [Set Up Python, uv and a Free Gemini API Key](set-up-python-uv-and-a-free-gemini-api-key/) — install your tools, save a key, and run a one-line hello to Gemini.
4. [Workflows vs Agents: Build the Tool-Calling Loop](workflows-vs-agents-build-the-tool-calling-loop/) — write a short agent loop and a fixed workflow, and see how they differ.
5. [The Integration Mess MCP Was Built to Fix](the-integration-mess-mcp-was-built-to-fix/) — why MCP exists, with a simple diagram. Slides only.
6. [Hosts, Clients and Servers: Who Talks to Whom](hosts-clients-and-servers-who-talks-to-whom/) — the three MCP roles, and a ready-made time server you can talk to from the terminal.
7. [Tools, Resources and Prompts: What a Server Can Offer](tools-resources-and-prompts-what-a-server-can-offer/) — ask a small cafe server what it offers, and see its one tool, one resource and one prompt.
8. [Stdio vs Streamable HTTP: Local and Remote Transports](stdio-vs-streamable-http-local-and-remote-transports/) — send the same request over stdio and over Streamable HTTP, and see that the answer is the same.
9. [Inside the New Stateless MCP Spec](inside-the-new-stateless-mcp-spec/) — try the newest MCP rules: ask the server who it is with server/discover, and order from two copies of it.
10. [Plug a Ready-Made Server into Claude Desktop](plug-a-ready-made-server-into-claude-desktop/) — add the official filesystem server to Claude Desktop, and fix a path you broke on purpose.
11. [The Same Server in VS Code with Copilot Free](the-same-server-in-vs-code-with-copilot-free/) — use the same filesystem server in VS Code with Copilot Free, and compare the two config formats.
12. [See Inside Any Server with the MCP Inspector](see-inside-any-server-with-the-mcp-inspector/) — try a server's tools by hand in the MCP Inspector, and read the messages it logs.
13. [Build a Working MCP Server in One Python File](build-a-working-mcp-server-in-one-python-file/) — build your own MCP server in one Python file, with one tool that saves a research note, and test it in the Inspector.
14. [Write Tool Descriptions a Model Gets Right First Time](write-tool-descriptions-a-model-gets-right-first-time/) — the Resource Guide and the files for this lecture.
15. [Serve Your Notes as Resources and Resource Templates](serve-your-notes-as-resources-and-resource-templates/) — the Resource Guide and the files for this lecture.
16. [Package Expert Instructions as Reusable Prompts](package-expert-instructions-as-reusable-prompts/) — the Resource Guide and the files for this lecture.
17. [Structured Results, Clean Errors and Your Server in Claude](structured-results-clean-errors-and-your-server-in-claude/) — the Resource Guide and the files for this lecture.
18. [Talk to Any Server with the Python Client](talk-to-any-server-with-the-python-client/) — the Resource Guide and the files for this lecture.
19. [Connect Many Servers to One Agent Loop](connect-many-servers-to-one-agent-loop/) — the Resource Guide and the files for this lecture.
20. [Elicitation: Let a Server Ask the User Mid-Task](elicitation-let-a-server-ask-the-user-mid-task/) — the Resource Guide and the files for this lecture.
21. [Sampling, Roots and Long Jobs in New Projects](sampling-roots-and-long-jobs-in-new-projects/) — the Resource Guide and the files for this lecture.
22. [Serve MCP over Streamable HTTP](serve-mcp-over-streamable-http/) — the Resource Guide and the files for this lecture.
23. [Protect Your Server with OAuth](protect-your-server-with-oauth/) — the Resource Guide and the files for this lecture.
24. [Put Your Server Online and Use It from Claude](put-your-server-online-and-use-it-from-claude/) — the Resource Guide and the files for this lecture.
25. [Get Listed in the Official MCP Registry](get-listed-in-the-official-mcp-registry/) — the Resource Guide and the files for this lecture.
26. [Prompt Chaining: Split a Big Job into Checked Steps](prompt-chaining-split-a-big-job-into-checked-steps/) — the Resource Guide and the files for this lecture.
27. [Routing: Send Each Request to the Right Specialist](routing-send-each-request-to-the-right-specialist/) — the Resource Guide and the files for this lecture.
28. [Parallelization: Run Several Calls at Once](parallelization-run-several-calls-at-once/) — the Resource Guide and the files for this lecture.
29. [Orchestrator-Workers: A Lead That Plans at Run Time](orchestrator-workers-a-lead-that-plans-at-run-time/) — the Resource Guide and the files for this lecture.
30. [Evaluator-Optimizer: A Reviewer That Sends Work Back](evaluator-optimizer-a-reviewer-that-sends-work-back/) — the Resource Guide and the files for this lecture.
31. [When One Agent Is Not Enough, and When It Is](when-one-agent-is-not-enough-and-when-it-is/) — the Resource Guide and the files for this lecture.
32. [The Supervisor Pattern: One Lead, Many Specialists](the-supervisor-pattern-one-lead-many-specialists/) — the Resource Guide and the files for this lecture.
33. [Handoffs vs Agents as Tools: Two Ways to Delegate](handoffs-vs-agents-as-tools-two-ways-to-delegate/) — the Resource Guide and the files for this lecture.
34. [Shared State and Memory Through an MCP Server](shared-state-and-memory-through-an-mcp-server/) — the Shared Workspace student pack: the Windows demo (.exe), guide and Python source.
35. [Context Isolation and Failure Recovery](context-isolation-and-failure-recovery/) — the Resource Guide and the files for this lecture.
36. [OpenAI Agents SDK: Agents, Handoffs and MCP Servers](openai-agents-sdk-agents-handoffs-and-mcp-servers/) — the Resource Guide and the files for this lecture.
37. [Team as a Graph with Checkpoints](team-as-a-graph-with-checkpoints/) — the Resource Guide and the files for this lecture.
38. [CrewAI: Roles, Tasks and a Manager Agent](crewai-roles-tasks-and-a-manager-agent/) — the Resource Guide and the files for this lecture.
39. [Google ADK Framework Decision Guide](google-adk-framework-decision-guide/) — the Resource Guide and the files for this lecture.
40. [Agent Cards, Tasks, Artifacts](agent-cards-tasks-artifacts/) — the Resource Guide and the files for this lecture.
41. [Remote Fact Checker](remote-fact-checker/) — the Resource Guide and the files for this lecture.
42. [MCP Depth, A2A Reach](mcp-depth-a2a-reach/) — the Resource Guide and the files for this lecture.
43. [Prompt Injection and Tool Poisoning](prompt-injection-tool-poisoning/) — the Resource Guide and the files for this lecture.
44. [Defend Your Team](defend-your-team/) — the Resource Guide and the files for this lecture.
45. [Trace Every Step](trace-every-step/) — the Resource Guide and the files for this lecture.
46. [Evals Prove Improvement](evals-prove-improvement/) — the Resource Guide and the files for this lecture.
47. [Cut Cost and Latency](cut-cost-and-latency/) — the Resource Guide and the files for this lecture.
48. [Plan the Research Newsroom](plan-the-research-newsroom/) — the Resource Guide and the files for this lecture.
49. [Assemble the Newsroom Servers](assemble-the-newsroom-servers/) — the Resource Guide and the files for this lecture.
50. [Wire the Editor, Researchers and Writer](wire-the-editor-researchers-and-writer/) — the Resource Guide and the files for this lecture.
51. [Add the Fact-Checker Loop, Tracing and Evals](add-the-fact-checker-loop-tracing-and-evals/) — the Resource Guide and the files for this lecture.
52. [Run the Newsroom on a Brand-New Topic](run-the-newsroom-on-a-brand-new-topic/) — the Resource Guide and the files for this lecture.
53. [Congratulations and Thank You](congratulations-and-thank-you/) — a closing thank-you. The folder holds the lecture guide.

## Assignments

Each section of the course ends with an assignment. Open the file for your section, do the steps, and check your work against the model answer inside it.

1. [Add a Second Tool](assignments/section-01-assignment-add-a-second-tool.md)
2. [Design a Server on Paper](assignments/section-02-assignment-design-a-server-on-paper.md)
3. [Connect and Inspect](assignments/section-03-assignment-connect-and-inspect.md)
4. [Extend the Notes Server](assignments/section-04-assignment-extend-the-notes-server.md)
5. [Your Own Two-Server Agent](assignments/section-05-assignment-your-own-two-server-agent.md)
6. [Go Live](assignments/section-06-assignment-go-live.md)
7. [Pick and Build a Pattern](assignments/section-07-assignment-pick-and-build-a-pattern.md)
8. [Build a Two-Specialist Team](assignments/section-08-assignment-build-a-two-specialist-team.md)
9. [Framework Face-Off](assignments/section-09-assignment-framework-face-off.md)
10. [Draw the Protocol Map](assignments/section-10-assignment-draw-the-protocol-map.md)
11. [Harden and Measure](assignments/section-11-assignment-harden-and-measure.md)
12. [Your Newsroom Briefing](assignments/section-12-assignment-your-newsroom-briefing.md)

## Keep your API key private

Your Gemini key belongs in a file named `.env` on your own computer. This repo only includes `.env.example`, which is a blank template. Do not put a real key in any file you commit, zip, or share. The repo is set to ignore `.env`, but you still should never paste a key into a guide, a screenshot, or a question in the course Q&A.

If a key ever leaks, delete it in Google AI Studio and create a new one.

## Where the files come from

Every lecture folder holds the files from that lecture's resources on Udemy. Later lectures build on the same project, so a later folder also contains the earlier project files.
