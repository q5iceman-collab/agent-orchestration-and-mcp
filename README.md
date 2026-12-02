# Agent Orchestration and MCP

This is the companion code and step-by-step guides for the Udemy course **MCP Agent Orchestration: Build Your AI Agent Dream Team**.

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

## Keep your API key private

Your Gemini key belongs in a file named `.env` on your own computer. This repo only includes `.env.example`, which is a blank template. Do not put a real key in any file you commit, zip, or share. The repo is set to ignore `.env`, but you still should never paste a key into a guide, a screenshot, or a question in the course Q&A.

If a key ever leaks, delete it in Google AI Studio and create a new one.

## This repo will grow

New lecture folders will be added here as later lectures are published. If a folder for a later lecture is not here yet, it has not been added to the repo.
