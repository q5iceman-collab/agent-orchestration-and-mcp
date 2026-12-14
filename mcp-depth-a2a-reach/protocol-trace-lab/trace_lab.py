"""One-click local lab for tracing A2A and MCP across two agent processes."""
import asyncio
import json
import subprocess
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

from lead import CARD, check
from trace_events import TRACE, record

ROOT = Path(__file__).resolve().parent
URL = 'http://127.0.0.1:8742'

def card():
    with urlopen(CARD, timeout=5) as response:
        return json.load(response)

class Handler(BaseHTTPRequestHandler):
    def send(self, data, content_type='application/json', status=200):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/':
            return self.send((ROOT/'trace.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path == '/card':
            return self.send(json.dumps(card()).encode())
        self.send_error(404)

    def do_POST(self):
        if self.path != '/run':
            return self.send_error(404)
        if self.headers.get('Origin') != URL:
            return self.send_error(403)
        try:
            TRACE.write_text('', encoding='utf-8')
            card()
            record('A2A', 'Discover specialist', 'The lead reads the checker Agent Card.', 'lead.py / agent_card')
            receipt = asyncio.run(check('2026-05-12'))
            events = [json.loads(line) for line in TRACE.read_text(encoding='utf-8').splitlines()]
            events.sort(key=lambda item: item['time_ns'])
            self.send(json.dumps({'receipt':receipt,'events':events}).encode())
        except Exception as exc:
            self.send(json.dumps({'error':str(exc)}).encode(),status=502)

if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 8742), Handler) as server:
        checker = subprocess.Popen([sys.executable,str(ROOT/'checker.py')])
        try:
            for _ in range(120):
                if checker.poll() is not None:
                    raise SystemExit('Checker did not start. Is port 8741 already in use?')
                try:
                    if card()['name'] == 'release_fact_checker':
                        break
                except OSError:
                    pass
                time.sleep(0.5)
            else:
                raise SystemExit('Checker did not become ready.')
            if '--no-browser' not in sys.argv:
                webbrowser.open(URL)
            print('Open', URL, 'and keep this launcher running.',flush=True)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            checker.terminate()
            checker.wait()
