"""Loopback-only operator console. The ephemeral bearer is carried in a URL fragment."""

import json, secrets
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import main


def server(root, port):
    token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code, obj, kind="application/json"):
            data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
            )
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host") != address:
                return self.reply(403, {})
            assets = {
                "/": ("panel.html", "text/html"),
                "/panel.css": ("panel.css", "text/css"),
                "/panel.js": ("panel.js", "text/javascript"),
            }
            if self.path in assets:
                name, kind = assets[self.path]
                return self.reply(
                    200, Path(__file__).with_name(name).read_bytes(), kind
                )
            self.reply(404, {})

        def do_POST(self):
            if (
                self.headers.get("Host") != address
                or self.headers.get("Origin") != "http://" + address
                or not secrets.compare_digest(
                    self.headers.get("Authorization", "").encode(),
                    ("Bearer " + token).encode(),
                )
            ):
                return self.reply(403, {})
            try:
                size = int(self.headers["Content-Length"])
                if not 0 < size <= 8192 or self.path != "/api":
                    return self.reply(400, {})
                args = json.loads(self.rfile.read(size))
                lengths = {
                    "status": 1,
                    "history": 1,
                    "metrics": 1,
                    "agents": 1,
                    "overview": 1,
                    "pause": 2,
                    "stop": 1,
                    "start": 1,
                    "inspect": 2,
                    "approve": 3,
                    "output": 2,
                    "review": 4,
                }
                if (
                    type(args) != list
                    or not args
                    or not all(type(i) == str for i in args)
                    or lengths.get(args[0]) != len(args)
                ):
                    return self.reply(400, {})
                self.reply(200, main(root, *args))
            except Exception:
                self.reply(409, {"error": "Kiểm tra trạng thái và quyền trong CLI."})

    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    address = "127.0.0.1:" + str(http.server_port)
    return http, "http://" + address + "/#" + token


def serve(root, port):
    http, url = server(root, port)
    with http:
        print(url, flush=True)
        http.serve_forever()
