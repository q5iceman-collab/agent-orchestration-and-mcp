"""Resolve portable project paths into Inspector's standard MCP configuration."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FETCH_ARGS=['-m','mcp_server_fetch','--no-readability-js','--timeout-ms','20000',
            '--allowed-hosts','en.wikipedia.org','arxiv.org','export.arxiv.org','info.arxiv.org']
def connections(python=None):
    python=python or sys.executable
    items={}
    for name in ('search','notes','workspace','publishing'):
        items[name]={'command':python,'args':['-m','servers.'+name],'cwd':str(ROOT)}
    items['fetch']={'command':python,'args':FETCH_ARGS,'cwd':str(ROOT)}
    return {'mcpServers':items}
if __name__=='__main__':
    session=connections()
    for spec in session['mcpServers'].values():spec['protocolEra']='modern'
    target=ROOT/'.inspector-session.json';target.write_text(json.dumps(session,indent=2),encoding='utf-8')
    print('Wrote local Inspector session for five servers (no credentials).')
