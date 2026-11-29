"""Serve woodland-empire/ for local play (phone, Termux or desktop).

Usage:  python tools/serve.py [port]      then open http://localhost:8090/game/

Same as `python -m http.server`, but makes sure .mjs files are sent as JavaScript
(older Python versions send them as application/octet-stream, which browsers refuse
to run as modules) and always serves this folder, wherever it is started from.
"""
import functools
import http.server
import mimetypes
import os
import sys

mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("text/javascript", ".js")
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript", ".js": "text/javascript"}

    def end_headers(self):
        # Always fetch the newest files after a git pull.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


print(f"Woodland Empire: open http://localhost:{port}/game/  (Ctrl+C to stop)")
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=root)).serve_forever()
