# Assignment: Draw the Protocol Map
Section 10: Agents Talking to Agents: The Agent-to-Agent Protocol

## Goal
Diagram a three-agent system and label every connection as MCP or A2A.

## Steps
1. Pick a system with three agents, for example a briefing lead, a fact-checker run by another team, and a translator.
2. Draw each agent and each tool or data server it uses.
3. Label every arrow MCP or A2A and add a one-line reason.
4. Mark where an Agent Card is read.

## What to submit
The diagram (photo, image or text) with every connection labelled and a reason for each.

## Model answer
```
[Briefing lead] --A2A--> [Fact-checker]   delegates a claim to an independent agent (reads its Agent Card at /.well-known/agent-card.json first)
[Briefing lead] --A2A--> [Translator]     asks another agent to do a job and return an artifact
[Briefing lead] --MCP--> [Notes server]   reads and saves its own notes (agent to tool)
[Fact-checker]  --MCP--> [Source server]  calls read-release to fetch the record (agent to data)
[Translator]    --MCP--> [Glossary server] looks up approved terms (agent to data)
```

## Common mistakes
- Labelling a tool call (agent to its own server) as A2A.
- Labelling an agent-to-agent call as MCP.
- Treating the Agent Card as proof of who runs the agent.
- Letting the lead call the fact-checker's source tool directly instead of asking the fact-checker.

Share your work and questions in the course Q&A.