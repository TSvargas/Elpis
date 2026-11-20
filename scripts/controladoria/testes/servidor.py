"""Servidor HTTP de teste, preso ao loopback e com credenciais sintéticas."""

from contextlib import contextmanager
from functools import partial
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import controladoria as c


@contextmanager
def servidor(router):
    class Handler(BaseHTTPRequestHandler):
        def call(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            status, result = router(self.command, self.path, self.headers, body)
            data = json.dumps(result).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_DELETE = call

        def log_message(self, *_args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        thread = Thread(target=http.serve_forever, kwargs={"poll_interval": .01}, daemon=True)
        thread.start()

        def connect(_host, timeout):
            return HTTPConnection(*http.server_address, timeout=timeout)

        try:
            yield partial(c.request, connect=connect)
        finally:
            http.shutdown()
            thread.join()
