"""Launch the pinned official Inspector against this project's actual servers."""
import argparse,hashlib,json,os,socket,subprocess,sys,urllib.request,zipfile
from pathlib import Path
from connection_config import ROOT,connections
NODE_VERSION='24.22.1'
INSPECTOR_VERSION='2.18.0'

def install_tools(tools):
    if sys.platform!='win32':
        raise RuntimeError('This recorded launcher is for Windows. See the guide for alternate OS setup.')
    tools.mkdir(parents=True,exist_ok=True)
    node_dir=tools/f'node-v{NODE_VERSION}-win-x64'
    if not (node_dir/'node.exe').is_file():
        name=node_dir.name+'.zip';url=f'https://nodejs.org/dist/v{NODE_VERSION}/'
        archive=tools/name
        print('Downloading the pinned portable Node runtime...',flush=True)
        urllib.request.urlretrieve(url+name,archive)
        manifest=urllib.request.urlopen(url+'SHASUMS256.txt',timeout=30).read().decode()
        expected=next(l.split()[0] for l in manifest.splitlines() if l.split()[-1]==name)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
            raise RuntimeError('Node archive checksum failed. Do not run this download.')
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                target=(tools/info.filename).resolve()
                if not target.is_relative_to(tools.resolve()):raise RuntimeError('Unsafe archive path')
            z.extractall(tools)
    inspector=tools/'inspector';inspector.mkdir(exist_ok=True)
    env=os.environ.copy();env['PATH']=str(node_dir)+os.pathsep+str(Path(sys.executable).parent)+os.pathsep+env['PATH']
    entry=inspector/'node_modules/@modelcontextprotocol/inspector/clients/launcher/build/index.js'
    if not entry.is_file():
        (inspector/'package.json').write_text(json.dumps({'dependencies':{'@modelcontextprotocol/inspector':INSPECTOR_VERSION},'allowScripts':{'@modelcontextprotocol/inspector@'+INSPECTOR_VERSION:True}}),encoding='utf-8')
        lock=ROOT/'inspector-package-lock.json'
        if lock.exists():
            (inspector/'package-lock.json').write_bytes(lock.read_bytes());command='ci'
        else:command='install'
        subprocess.run([str(node_dir/'npm.cmd'),command,'--prefix',str(inspector)],env=env,check=True)
    return node_dir/'node.exe',entry,env

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--tools',type=Path,default=ROOT/'.tools');args=parser.parse_args()
    node,entry,env=install_tools(args.tools.resolve())
    session=connections()
    for spec in session['mcpServers'].values():
        spec['command']=Path(sys.executable).name
        spec['protocolEra']='modern'
    config=ROOT/'.inspector-session.json';config.write_text(json.dumps(session,indent=2),encoding='utf-8')
    for port in range(6274,6295):
        with socket.socket() as sock:
            try:sock.bind(('127.0.0.1',port));break
            except OSError:continue
    else:raise RuntimeError('No local Inspector port available')
    env['CLIENT_PORT']=str(port);env['MCP_AUTO_OPEN_ENABLED']='true';env['MCP_STORAGE_DIR']=str(ROOT/'.inspector-state')
    print('Opening official MCP Inspector with five server connections. Keep this launcher open.',flush=True)
    subprocess.run([str(node),str(entry),'--web','--config',str(config)],env=env,check=True)

if __name__=='__main__':main()
