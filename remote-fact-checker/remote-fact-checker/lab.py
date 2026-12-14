"""Start the checker and the local lab. Close the launcher to end the session."""
import asyncio
import json
import subprocess
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError

from lead import CARD, check

ROOT = Path(__file__).resolve().parent
LAB = "http://127.0.0.1:8742"

def read_card():
    with urlopen(CARD, timeout=3) as response:
        return json.load(response)

class Lab(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply((ROOT / "lab.html").read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/card":
            try:
                self.reply(json.dumps(read_card()).encode())
            except (URLError, OSError) as exc:
                self.reply(json.dumps({"error": str(exc)}).encode(), status=503)
        else:
            self.send_error(404)

    def do_POST(self):
        cases = {"/draft": "2026-05-12", "/corrected": "2026-05-14"}
        if self.path not in cases:
            return self.send_error(404)
        if self.headers.get("Origin") != LAB:
            return self.send_error(403)
        try:
            result = asyncio.run(check(cases[self.path]))
            self.reply(json.dumps(result).encode())
        except Exception as exc:
            self.reply(json.dumps({"error": str(exc)}).encode(), status=502)

if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8742), Lab) as server:
        checker = None
        try:
            if "--existing-checker" not in sys.argv:
                checker = subprocess.Popen([sys.executable, str(ROOT / "checker.py")])
            for attempt in range(120):
                if checker and checker.poll() is not None:
                    raise SystemExit("Checker could not start. Check whether port 8741 is already in use.")
                try:
                    if read_card()["name"] == "release_fact_checker":
                        break
                except (URLError, OSError):
                    pass
                time.sleep(0.5)
            else:
                raise SystemExit("Checker did not become ready on port 8741.")
            if "--no-browser" not in sys.argv:
                webbrowser.open(LAB)
            print("Open", LAB, "and leave this window running.", flush=True)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            if checker and checker.poll() is None:
                checker.terminate()
                checker.wait()

