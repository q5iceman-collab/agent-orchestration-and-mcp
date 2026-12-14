from mcp.server.mcpserver.exceptions import ToolError
"""Real discovery through public Wikipedia and arXiv APIs."""
import html,json,re,urllib.request,urllib.parse,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from typing import Annotated
from pydantic import BaseModel,Field
from mcp.server import MCPServer
from servers.common import arxiv_slot
server=MCPServer('Newsroom Search')
UA='NewsroomCourseDemo/1.0 (educational MCP server)'
class Source(BaseModel):
    title:str
    url:str
    snippet:str
    provider:str
class SearchResult(BaseModel):
    query:str
    sources:list[Source]
    retrieved_at:str
def get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=25) as r:
            data=r.read(2_000_001)
            if len(data)>2_000_000:raise ToolError('API response exceeded 2 MB')
            return data
    except Exception as e:raise ToolError('Public search request failed; retry later or use the other provider') from e
@server.tool()
def search_wikipedia(query:Annotated[str,Field(min_length=2,max_length=200)],limit:Annotated[int,Field(ge=1,le=5)]=2)->SearchResult:
    """Discover Wikipedia articles. Return titles, source URLs and short snippets, not a verified briefing."""
    params=urllib.parse.urlencode({'action':'query','list':'search','srsearch':query,'srlimit':limit,'format':'json'})
    data=json.loads(get('https://en.wikipedia.org/w/api.php?'+params))
    if 'error' in data:raise ToolError('Wikipedia rejected the query')
    sources=[Source(title=x['title'],url='https://en.wikipedia.org/?curid='+str(x['pageid']),
                    snippet=html.unescape(re.sub('<[^>]+>','',x.get('snippet',''))),provider='Wikipedia')
             for x in data.get('query',{}).get('search',[])]
    return SearchResult(query=query,sources=sources,retrieved_at=datetime.now(timezone.utc).isoformat())
@server.tool()
def search_arxiv(query:Annotated[str,Field(min_length=2,max_length=200)],limit:Annotated[int,Field(ge=1,le=3)]=1)->SearchResult:
    """Search arXiv's Atom API for research papers. Advanced query syntax is accepted; preprints are not automatically verified facts."""
    arxiv_slot()
    params=urllib.parse.urlencode({'search_query':query,'start':0,'max_results':limit})
    feed=ET.fromstring(get('https://export.arxiv.org/api/query?'+params))
    ns={'a':'http://www.w3.org/2005/Atom'};sources=[]
    for e in feed.findall('a:entry',ns):
        url=e.findtext('a:id','',ns).replace('http://','https://',1)
        if '/api/errors' in url:raise ToolError('arXiv rejected the query syntax')
        sources.append(Source(title=' '.join(e.findtext('a:title','',ns).split()),url=url,
                              snippet=' '.join(e.findtext('a:summary','',ns).split())[:700],provider='arXiv'))
    return SearchResult(query=query,sources=sources,retrieved_at=datetime.now(timezone.utc).isoformat())
if __name__=='__main__':server.run(transport='stdio')
