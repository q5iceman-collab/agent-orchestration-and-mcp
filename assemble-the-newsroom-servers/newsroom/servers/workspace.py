from mcp.server.mcpserver.exceptions import ToolError
"""Shared draft state, separate from approved output files."""
import json
from typing import Annotated
from pydantic import BaseModel,Field
from mcp.server import MCPServer
from servers.common import connect,slug
server=MCPServer('Newsroom Workspace')
class Draft(BaseModel):
    id:str
    markdown:str
    note_ids:list[str]
@server.tool()
def save_draft(draft_id:str,markdown:Annotated[str,Field(min_length=10,max_length=20000)],note_ids:Annotated[list[str],Field(min_length=1,max_length=20)])->Draft:
    """Create or revise a draft linked to existing note IDs. This does not publish or certify its facts."""
    slug(draft_id)
    with connect() as c:
        for note_id in note_ids:
            if c.execute('SELECT id FROM notes WHERE id=?',(note_id,)).fetchone() is None:raise ToolError('Unknown note ID: '+note_id)
        c.execute('INSERT OR REPLACE INTO drafts VALUES (?,?,?)',(draft_id,markdown,json.dumps(note_ids)))
    return Draft(id=draft_id,markdown=markdown,note_ids=note_ids)
@server.tool()
def read_draft(draft_id:str)->Draft:
    """Read the current draft and its linked note IDs."""
    slug(draft_id)
    with connect() as c:row=c.execute('SELECT markdown,note_ids FROM drafts WHERE id=?',(draft_id,)).fetchone()
    if not row:raise ToolError('Draft not found')
    return Draft(id=draft_id,markdown=row[0],note_ids=json.loads(row[1]))
if __name__=='__main__':server.run(transport='stdio')
