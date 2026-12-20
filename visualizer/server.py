"""Zero-dependency Python HTTP + SSE server for the TinyPulse Observatory UI."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import queue

UI_FILE = Path(__file__).resolve().parent / "ui" / "index.html"


def create_server(bridge, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def do_GET(self):
            if self.path == "/" or self.path == "/index.html":
                html = UI_FILE.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)
                return

            if self.path == "/stream":
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                q = bridge.subscribe()
                try:
                    while True:
                        try:
                            msg = q.get(timeout=1.0)
                            self.wfile.write(f"data: {msg}\n\n".encode("utf-8"))
                            self.wfile.flush()
                        except queue.Empty:
                            self.wfile.write(b": ping\n\n")
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    bridge.unsubscribe(q)
                return

            self.send_error(404)

    return ThreadingHTTPServer((host, port), Handler)