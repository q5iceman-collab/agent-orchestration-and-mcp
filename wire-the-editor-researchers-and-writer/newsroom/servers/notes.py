"""Durable attributed notes; source text remains untrusted data."""
import uuid
from typing import Annotated
from pydantic import BaseModel,Field
from mcp.server import MCPServer
from servers.common import connect,validate_url
server=MCPServer('Newsroom Notes')
class Note(BaseModel):
    id:str
    topic:str
    content:str
    source_url:str
class NoteList(BaseModel):
    notes:list[Note]
@server.tool()
def save_note(topic:Annotated[str,Field(min_length=2,max_length=160)],content:Annotated[str,Field(min_length=5,max_length=4000)],source_url:str)->Note:
    """Save one research note with its source URL. Returns a durable note ID for the shared workspace."""
    validate_url(source_url);note=Note(id=uuid.uuid4().hex[:12],topic=topic,content=content,source_url=source_url)
    with connect() as c:c.execute('INSERT INTO notes VALUES (?,?,?,?)',(note.id,topic,content,source_url))
    return note
@server.tool()
def list_notes(topic:Annotated[str,Field(min_length=2,max_length=160)])->NoteList:
    """Read saved notes for an exact topic, including their source URLs."""
    with connect() as c:rows=c.execute('SELECT id,topic,content,source_url FROM notes WHERE topic=? ORDER BY rowid LIMIT 50',(topic,)).fetchall()
    return NoteList(notes=[Note(id=r[0],topic=r[1],content=r[2],source_url=r[3]) for r in rows])
if __name__=='__main__':server.run(transport='stdio')
