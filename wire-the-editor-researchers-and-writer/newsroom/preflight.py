"""Run real foundation checks. Does not run the newsroom agents."""
import asyncio, copy, json, sys
from pathlib import Path
from importlib.metadata import version
from mcp import Client, StdioServerParameters

ROOT = Path(__file__).resolve().parent
def load_config():
    return json.loads((ROOT/'config.json').read_text(encoding='utf-8'))

def validate_config(config):
    required = {'editor', 'researcher', 'writer', 'fact_checker'}
    if not required.issubset(config.get('roles', {})):
        raise ValueError('Required role missing: ' + ', '.join(sorted(required-set(config.get('roles', {})))))
    if config['sdk']['version'] != '2.3.0':
        raise ValueError('Use the tested capstone MCP version: 2.3.0')
    if config['sdk']['server_api'] != 'MCPServer' or config['sdk']['client_api'] != 'Client':
        raise ValueError('Use the v2 MCPServer and Client APIs in this project')
    for role, spec in config['roles'].items():
        if not set(spec['servers']).issubset(config['servers']):
            raise ValueError('Unknown server in role: ' + role)
    for role in ('researcher', 'writer', 'fact_checker'):
        if 'publishing' in config['roles'][role]['servers']:
            raise ValueError('Publishing is reserved for the editor; runtime enforcement comes later')
    for key in ('max_model_steps','max_review_rounds','max_output_tokens_per_call'):
        if type(config['budgets'][key]) is not int or config['budgets'][key] <= 0:
            raise ValueError('Budget must be a positive integer: ' + key)
    for role in required:
        if not (ROOT/'agents'/f'{role}.py').is_file():
            raise ValueError('Missing starter module: ' + role)
    for server in config['servers'].values():
        if server['module'] and not (ROOT/server['module']).is_file():
            raise ValueError('Missing starter: ' + server['module'])
    for folder in ('workspace','outputs','evals'):
        if not (ROOT/folder).is_dir(): raise ValueError('Missing folder: ' + folder)
    return True

async def check_foundation():
    config = load_config()
    validate_config(config)
    actual = version('mcp')
    if actual != config['sdk']['version']:
        raise ValueError('Installed MCP ' + actual + '; run Setup and Open.cmd for the pinned environment')
    params = StdioServerParameters(command=sys.executable,args=[str(ROOT/'diagnostics'/'probe_server.py')],cwd=ROOT)
    async with asyncio.timeout(15):
        async with Client(params) as client:
            tools = await client.list_tools()
            if 'readiness' not in [t.name for t in tools.tools]:
                raise ValueError('Probe tool was not listed')
            reply = await client.call_tool('readiness',{'project':config['project']})
            data = reply.structured_content
            if reply.is_error or not data or data.get('ready') is not True:
                raise ValueError('Probe failed to return the expected typed result')
            return {'status':'PASS','sdk':actual,'protocol':client.protocol_version,
                    'checks':['Project folders and starter modules','Required roles and server references',
                              'Pinned MCP 2.3.0 environment','Real stdio subprocess connection',
                              'Tool listing and structured readiness result'],
                    'result':data,'scope':'SDK readiness only. No agents, web research or Gemini call executed.'}

def missing_role_check():
    changed=copy.deepcopy(load_config());changed['roles'].pop('writer')
    try: validate_config(changed)
    except ValueError as error:
        validate_config(load_config())
        return {'status':'EXPECTED REJECTION','message':str(error),
                'recovery':'Original config is unchanged and validates successfully.',
                'scope':'Deliberately incomplete config checked in memory, not an agent runtime failure.'}
    raise RuntimeError('Incomplete configuration was incorrectly accepted')

if __name__ == '__main__':
    print(json.dumps(asyncio.run(check_foundation()),indent=2))
