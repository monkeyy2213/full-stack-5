"""Статический сервер с gzip для текстовых файлов (как GitHub Pages)."""
import functools, gzip, mimetypes, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TEXT = (".html", ".css", ".js", ".less", ".svg")


class Handler(BaseHTTPRequestHandler):
    root = None
    gz = True
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        f = (self.root / path.lstrip("/")).resolve()
        if not f.is_file() or self.root not in f.parents:
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        data = f.read_bytes()
        ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
        if f.suffix == ".less":
            ctype = "text/css"
        if ctype.startswith("text/") or f.suffix in TEXT:
            ctype += "; charset=utf-8" if "charset" not in ctype else ""
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        if self.gz and f.suffix in TEXT:
            data = gzip.compress(data, 6)
            self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "max-age=600")
        self.end_headers()
        self.wfile.write(data)


def start(root, gz=True):
    h = type("H", (Handler,), {"root": Path(root).resolve(), "gz": gz})
    srv = ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]
