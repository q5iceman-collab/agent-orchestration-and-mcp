from mcp.server.mcpserver.exceptions import ToolError
"""Write cited Markdown only inside this project's outputs folder."""
import json,hashlib,re
from pydantic import BaseModel
from mcp.server import MCPServer
from servers.common import ROOT,connect,slug
server=MCPServer('Newsroom Publishing')
class Receipt(BaseModel):
    file:str
    sha256:str
    bytes:int
    existing:bool
@server.tool()
def publish_draft(draft_id:str,output_name:str)->Receipt:
    """Save a draft with citations to outputs/<output_name>.md. Reject paths, missing sources and conflicting overwrites. This validates structure, not factual accuracy."""
    slug(draft_id);slug(output_name)
    with connect() as c:
        row=c.execute('SELECT markdown,note_ids FROM drafts WHERE id=?',(draft_id,)).fetchone()
        if not row:raise ToolError('Draft not found')
        body,note_ids=row[0],json.loads(row[1])
        urls=[c.execute('SELECT source_url FROM notes WHERE id=?',(n,)).fetchone()[0] for n in note_ids]
    if not re.search(r'\[[1-9][0-9]*\]',body) or not all(url in body for url in urls):
        raise ToolError('Draft needs citation markers and every linked source URL before publishing')
    folder=(ROOT/'outputs').resolve();folder.mkdir(exist_ok=True)
    target=folder/(output_name+'.md');payload=body.encode('utf-8');existing=False
    try:
        with target.open('xb') as f:f.write(payload)
    except FileExistsError:
        if target.read_bytes()!=payload:raise ToolError('Output already exists with different content; choose a new name')
        existing=True
    return Receipt(file='outputs/'+target.name,sha256=hashlib.sha256(payload).hexdigest(),bytes=len(payload),existing=existing)
if __name__=='__main__':server.run(transport='stdio')
