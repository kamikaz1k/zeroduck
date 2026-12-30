"""Single-operation worker for a private Kubernetes service."""

import json
import os
import re
import signal
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import compare_digest
from time import monotonic

from r2_pages import check, encode
from remote_worker import MAX_REQUEST, handler, origin

draining = False


class Context:
    def __init__(self):
        self.end = monotonic() + 300

    def get_remaining_time_in_millis(self):
        return max(0, int(1000 * (self.end - monotonic())))


class Worker(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(20)

    def log_message(self, *args):
        pass

    def answer(self, code, data=None):
        body = encode(data) if data is not None else b""
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.answer(200 if self.path == "/ready" and not draining else 503)

    def do_POST(self):
        if draining:
            return self.answer(503)
        if self.path != "/task" or not compare_digest(
            self.headers.get("Authorization", "").encode(), self.server.auth
        ):
            return self.answer(403)
        lengths = self.headers.get_all("Content-Length") or []
        if (
            len(lengths) != 1
            or not re.fullmatch("[1-9][0-9]{0,6}", lengths[0])
            or int(lengths[0]) > MAX_REQUEST
            or "Transfer-Encoding" in self.headers
        ):
            return self.answer(413)
        context = Context()
        try:
            raw = self.rfile.read(int(lengths[0]))
            event = json.loads(raw)
            check(len(raw) == int(lengths[0]) and encode(event) == raw, "request encoding")
        except (ValueError, TypeError, RecursionError):
            return self.answer(400)
        if draining:
            return self.answer(503)
        self.answer(200, handler(event, context))


def drain(*args):
    global draining
    draining = True


def serve():
    token = os.environ["ZD_WORKER_TOKEN"]
    check(re.fullmatch("[0-9a-f]{64}", token), "configure a worker token")
    origin()
    signal.signal(signal.SIGTERM, drain)
    signal.signal(signal.SIGINT, drain)
    with HTTPServer(("0.0.0.0", 8080), Worker) as server:
        server.auth = ("Bearer " + token).encode()
        server.timeout = 0.4
        while not draining:
            server.handle_request()


if __name__ == "__main__":
    serve()
