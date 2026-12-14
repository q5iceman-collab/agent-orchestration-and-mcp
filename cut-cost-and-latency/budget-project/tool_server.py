import asyncio
from pathlib import Path
from mcp.server.fastmcp import FastMCP
root=Path(__file__).resolve().parent
server=FastMCP('Budget Lesson Sources')
@server.tool()
async def read_source(source_id:int)->str:
    """Read one of two fixed course reference fixtures."""
    if source_id not in (1,2):raise ValueError('Unknown source ID')
    return await asyncio.to_thread((root/f'source-{source_id}.md').read_text,encoding='utf-8')
server.run()
