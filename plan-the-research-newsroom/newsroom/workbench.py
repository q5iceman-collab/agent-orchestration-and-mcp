"""Local teaching workbench; no credentials read, no remote API requests."""
import asyncio, json, socket, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from preflight import ROOT, load_config, check_foundation, missing_role_check
ALLOWED = ['config.json','requirements.txt','agents/editor.py','agents/researcher.py',
           'agents/writer.py','agents/fact_checker.py','servers/search.py','servers/publishing.py',
           'diagnostics/probe_server.py','preflight.py']
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        try:
            if self.path == '/':
                data=(ROOT/'Newsroom Workbench.html').read_bytes();kind='text/html; charset=utf-8'
            elif self.path == '/api/project':
                data=json.dumps({'config':load_config(),'files':{p:(ROOT/p).read_text(encoding='utf-8') for p in ALLOWED}}).encode();kind='application/json'
            else:self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
        except Exception:
            self.send_error(500,'Project files unavailable. Check the extracted folder.')
    def do_POST(self):
        # No browser-supplied file paths, keys, shell commands or model requests.
        if self.headers.get('Origin') != 'http://'+self.headers.get('Host',''):
            self.send_error(403);return
        try:
            if self.path == '/api/check': result=asyncio.run(check_foundation())
            elif self.path == '/api/missing-role':result=missing_role_check()
            else:self.send_error(404);return
        except Exception as error:
            result={'status':'CHECK FAILED','message':str(error),'recovery':'Use the supplied setup launcher and restore config.json from the starter.'}
        data=json.dumps(result).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data)
if __name__ == '__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    url='http://127.0.0.1:'+str(server.server_port)
    print('Newsroom Workbench:',url,flush=True)
    webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:server.server_close()
