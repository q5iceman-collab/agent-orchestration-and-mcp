"""Live MCP checks, on the same servers the Inspector uses. No agent or model execution."""
import asyncio,json,sys
from pathlib import Path
from mcp import Client,StdioServerParameters
from connection_config import connections
ROOT=Path(__file__).resolve().parent
async def main():
    report={'servers':{},'scope':'Live public APIs and durable local tools, no Gemini or agent team run.'}
    clients={};stack=__import__('contextlib').AsyncExitStack()
    async with stack:
        for name,spec in connections()['mcpServers'].items():
            client=await stack.enter_async_context(Client(StdioServerParameters(**spec),read_timeout_seconds=45))
            tools=await client.list_tools();clients[name]=client
            report['servers'][name]={'tools':[t.name for t in tools.tools],'protocol':client.protocol_version}
        async def call(server,tool,args):
            reply=await clients[server].call_tool(tool,args)
            if reply.is_error:raise RuntimeError(server+': '+str(reply.content))
            return reply.structured_content or {'text':' '.join(getattr(b,'text','') for b in reply.content)}
        wiki=await call('search','search_wikipedia',{'query':'Model Context Protocol','limit':2})
        arxiv=await call('search','search_arxiv',{'query':'ti:"Retrieval-Augmented Generation"','limit':1})
        assert wiki['sources'] and arxiv['sources']
        fetched=await call('fetch','fetch',{'url':'https://en.wikipedia.org/wiki/Model_Context_Protocol','max_length':1200})
        note=await call('notes','save_note',{'topic':'MCP newsroom','content':'MCP exposes tools and data to applications. This is a server check, not an independently fact-checked briefing.','source_url':'https://en.wikipedia.org/wiki/Model_Context_Protocol'})
        body='# Server check\n\nMCP exposes tools and data to applications. [1]\n\n## Sources\n[1] https://en.wikipedia.org/wiki/Model_Context_Protocol\n'
        draft=await call('workspace','save_draft',{'draft_id':'server-check','markdown':body,'note_ids':[note['id']]})
        readback=await call('workspace','read_draft',{'draft_id':'server-check'});assert readback['markdown']==body
        rejected=await clients['publishing'].call_tool('publish_draft',{'draft_id':'server-check','output_name':'../escape'})
        assert rejected.is_error
        receipt=await call('publishing','publish_draft',{'draft_id':'server-check','output_name':'server-check'})
        assert (ROOT/receipt['file']).read_text()==body
        report.update({'wikipedia':wiki,'arxiv':arxiv,'fetch_preview':fetched,'note':note,'draft':draft,'path_traversal_rejected':True,'receipt':receipt})
    (ROOT/'server-check-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':asyncio.run(main())
