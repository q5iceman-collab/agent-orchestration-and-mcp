# Assignment: Design a Server on Paper
Section 2: MCP Architecture in Plain English

## Goal
Design an MCP server for a system you use, placing each feature in the right primitive and choosing a transport.

## Steps
1. Pick one system you use: a wiki, a calendar or a database.
2. List two to four tools (actions the model chooses), one to three resources (read-only data the app attaches) and one or two prompts (ready-made requests the user picks).
3. For each item, write one line saying who controls it: model, app or user.
4. Choose stdio or Streamable HTTP and give one sentence of reasons: is it on your computer just for you, or shared over a network?

## What to submit
A short table or list with the system, the tools, resources and prompts with their owners, and the transport with your reason.

## Model answer
System: team calendar.

| Item | Primitive | Controlled by | Why |
|---|---|---|---|
| create_event(title, start, end) | Tool | Model | It changes the calendar |
| cancel_event(event_id) | Tool | Model | It changes the calendar |
| calendar://today | Resource | App | Read-only list of today's events |
| calendar://week/{date} | Resource (template) | App | Read-only events for any week |
| plan-my-week | Prompt | User | A request the user picks from a menu |

Transport: Streamable HTTP, because the calendar is shared by the whole team and runs on a server, not on one laptop. If the server only read a calendar file on your own machine, stdio would be the right choice.

## Common mistakes
- Treating read-only data (today's events) as a tool instead of a resource.
- Picking Streamable HTTP for a helper that only runs on your own machine.
- Making a prompt something the model triggers on its own; prompts are picked by the user.
- Mixing up the roles: the host is the app, the client lives inside the host, and the server offers the features.

Share your work and questions in the course Q&A.