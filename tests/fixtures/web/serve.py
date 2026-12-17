"""Disposable loopback-only browser fixture. One run has exactly one box."""
import sqlite3
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "boxes"))
from boxes import reserve


class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body=b"", content_type="text/plain"):
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/":
            return self.respond(404)
        self.respond(200, (HERE / "index.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.path != "/reservation" or self.headers.get("Origin") != self.server.origin:
            return self.respond(403)
        self.respond(reserve(self.server.db, "Palermo", 1))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work, ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.db = Path(work) / "demo.sqlite"
        server.origin = f"http://127.0.0.1:{server.server_port}"
        db = sqlite3.connect(server.db)
        db.execute("CREATE TABLE boxes(shop TEXT, id INTEGER, stock INTEGER, PRIMARY KEY(shop,id))")
        db.execute("INSERT INTO boxes VALUES ('Palermo',1,1)")
        db.commit()
        db.close()
        print(server.origin, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
