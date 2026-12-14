import asyncio
import os
import sys

# The filesystem server prints a few startup lines on stderr. Hide them, so the output stays clean.
sys.stderr = open(os.devnull, "w")

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import Client, StdioServerParameters

load_dotenv()
gemini = genai.Client()
MODEL = "gemini-3.5-flash-lite"

# How to start each server: the same commands you used before.
SERVERS = {
    "notes": StdioServerParameters(command="uv", args=["run", "notes_server.py"]),
    "files": StdioServerParameters(
        command="npx",
        args=["-y", "@modelcontextprotocol/server-filesystem@2.4.1", "sort-me"],
    ),
}

def to_gemini(tool, prefix):
    """Turn one MCP tool into a Gemini function, with the server's prefix on its name."""
    return types.FunctionDeclaration(
        name=f"{prefix}_{tool.name}",
        description=tool.description,
        parameters_json_schema=tool.input_schema,
    )

def result_text(result):
    """Join the text parts of a tool result into one string."""
    return "\n".join(part.text for part in result.content if getattr(part, "text", None))

async def main():
    question = "List the files in the folder. Save a note under the topic files about the file count."
    async with Client(SERVERS["notes"]) as notes, Client(SERVERS["files"]) as files:
        clients = {"notes": notes, "files": files}

        # 1. Load the tools from both servers, and give each name a prefix.
        declarations = []
        routes = {}                       # prefixed name -> (server prefix, real tool name)
        for prefix, client in clients.items():
            tools = (await client.list_tools()).tools
            for tool in tools:
                declarations.append(to_gemini(tool, prefix))
                routes[f"{prefix}_{tool.name}"] = (prefix, tool.name)
        print("Tools loaded from both servers:")
        for prefix in clients:
            names = [name for name in routes if name.startswith(prefix + "_")]
            shown = ", ".join(names[:3])
            more = f", ... ({len(names)} tools)" if len(names) > 3 else ""
            print(f"- {prefix}: {shown}{more}")

        config = types.GenerateContentConfig(
            system_instruction=(
                "You have tools from two servers. Names that start with files_ come from the filesystem server. "
                "Names that start with notes_ come from the Research Notes server. "
                "For the filesystem, use the path . for the folder you are allowed to use. "
                "Do the steps in the order the user asks. "
                "Keep your final answer to one short sentence, under fifteen words."
            ),
            tools=[types.Tool(function_declarations=declarations)],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )

        # 2. The agent loop: ask Gemini, run the tool it asks for, send the answer back.
        print("\nQuestion:", question)
        messages = [types.Content(role="user", parts=[types.Part(text=question)])]
        while True:
            reply = gemini.models.generate_content(model=MODEL, contents=messages, config=config)
            if not reply.function_calls:
                ans = [ln for ln in reply.text.splitlines() if ln.strip()]
                print("\nAnswer:", ans[0] if ans else "")
                for ln in ans[1:]:
                    print("       ", ln)
                break
            messages.append(reply.candidates[0].content)
            answers = []
            for call in reply.function_calls:
                prefix, real_name = routes[call.name]      # 3. route to the right server
                print(f"\nGemini asks for: {call.name} {dict(call.args)}")
                print(f"  -> sent to the {prefix} server as {real_name}")
                result = await clients[prefix].call_tool(real_name, dict(call.args))
                text = result_text(result)
                lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
                if lines[:1] == ["{"]:
                    # Show the result fields on one line, without the repeated "message".
                    fields = [ln.rstrip(",").replace('"', "") for ln in lines[1:]
                              if ":" in ln and not ln.strip().startswith('"message"')]
                    lines = ["{ " + ", ".join(fields) + " }"]
                short = "  ".join(lines).replace("[FILE] ", "").replace("[DIR] ", "")
                if len(short) > 150:
                    short = short[:147] + "..."
                print("  <- result:", short)
                answers.append(types.Part.from_function_response(
                    name=call.name, response={"result": text}))
            messages.append(types.Content(role="user", parts=answers))

asyncio.run(main())
