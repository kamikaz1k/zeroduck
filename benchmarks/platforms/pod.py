"""Single-operation worker for a private Kubernetes service."""

from collections import OrderedDict
from contextlib import ExitStack
import json
import os
import re
import select
import signal
from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import compare_digest
from time import monotonic

from r2_pages import check, encode, hexword
from remote_worker import MAX_REQUEST, handler, origin

draining = False
MAX_FINISHED = 256


class Context:
    def __init__(self, connection=None):
        self.end = monotonic() + 300
        self.connection = connection

    def disconnected(self):
        # A synchronous /task connection carries exactly one request.
        # Once its body was consumed, EOF or further input ends that task.
        return self.connection is not None and bool(select.select([self.connection], [], [], 0)[0])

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
        node = getattr(self.server, "exchange", None)
        if (
            self.path == "/ready"
            and not draining
            and node is not None
            and compare_digest(self.headers.get("Authorization", "").encode(), self.server.auth)
        ):
            from remote_worker import INSTANCE

            return self.answer(200, dict(slot=node.slot, instance=INSTANCE))
        self.answer(200 if self.path == "/ready" and not draining else 503)

    def do_POST(self):
        if draining:
            return self.answer(503)
        if getattr(self.server, "exchange", None) is not None and self.path.startswith(
            "/exchange/"
        ):
            from exchange_node import CLEAR, FOLD, JOIN, MAP, OWNER, TRIM, serve_request

            return serve_request(self, (JOIN, MAP, FOLD, OWNER, TRIM, CLEAR))
        if self.path not in ("/task", "/finished") or not compare_digest(
            self.headers.get("Authorization", "").encode(), self.server.auth
        ):
            return self.answer(403)
        lengths = self.headers.get_all("Content-Length") or []
        if (
            len(lengths) != 1
            or not re.fullmatch("[1-9][0-9]{0,6}", lengths[0])
            or int(lengths[0]) > (128 if self.path == "/finished" else MAX_REQUEST)
            or "Transfer-Encoding" in self.headers
        ):
            return self.answer(413)
        context = Context(self.connection)
        try:
            raw = self.rfile.read(int(lengths[0]))
            event = json.loads(raw)
            check(
                len(raw) == int(lengths[0]) and encode(event) == raw, "request encoding"
            )
            if self.path == "/finished":
                check(
                    type(event) is dict and set(event) == {"ticket"},
                    "invalid status request",
                )
                ticket = hexword(event["ticket"])
                return self.answer(
                    200, {"ticket": ticket, "done": ticket in self.server.finished}
                )
            ids = self.headers.get_all("X-ZeroDuck-Ticket") or []
            check(len(ids) <= 1, "conflicting tickets")
            ticket = hexword(ids[0]) if ids else None
        except (ValueError, TypeError, RecursionError):
            return self.answer(400)
        if draining:
            return self.answer(503)
        if ticket and ticket in self.server.finished:
            return self.answer(409)
        if isinstance(event, dict) and event.get("rpc") == "ZQW2":
            # One synchronous close-delimited reply. Only a complete
            # end receipt can commit the coordinator's provisional merge.
            self.close_connection = True
            self.send_response(200)
            self.send_header("Content-Type", "application/x-zeroduck-batches")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            context.batch_write = self.wfile.write
            handler(event, context)
            return
        result = handler(event, context)
        if isinstance(event, dict) and event.get("rpc") == "ZQW1":
            # A different worker may have failed while we were preparing
            # the final response. There is no saved reply or retry ticket.
            self.close_connection = True
            if not context.disconnected():
                try:
                    self.answer(200, result)
                except (BrokenPipeError, ConnectionResetError):
                    pass
            return
        # This server executes one invocation synchronously. Only record
        # completion after the handler has released the query resources,
        # but before the response can be lost. No raw request is cached.
        if ticket and "receipt" in result:
            self.server.finished[ticket] = None
            if len(self.server.finished) > MAX_FINISHED:
                self.server.finished.popitem(last=False)
        self.answer(200, result)


def drain(*args):
    global draining
    draining = True


def serve(*, tls=None, exchange=None, on_ready=None):
    token = os.environ["ZD_WORKER_TOKEN"]
    check(re.fullmatch("[0-9a-f]{64}", token), "configure a worker token")
    origin()
    signal.signal(signal.SIGTERM, drain)
    signal.signal(signal.SIGINT, drain)
    with ExitStack() as stack:
        server = stack.enter_context(HTTPServer(("0.0.0.0", 8080), Worker))
        if tls is not None:
            server.socket = tls.wrap_socket(server.socket, server_side=True)
        server.auth = ("Bearer " + token).encode()
        server.exchange = exchange
        if exchange is not None:
            from threading import Thread
            from exchange_node import PULL, serve_request

            class Download(Worker):
                def do_POST(self):
                    return serve_request(self, (PULL,))

            check(tls is not None, "peer exchange requires TLS")
            data = stack.enter_context(HTTPServer(("0.0.0.0", 8081), Download))
            data.socket = tls.wrap_socket(data.socket, server_side=True)
            data.auth, data.exchange = server.auth, exchange
            thread = Thread(target=data.serve_forever, args=(0.1,), daemon=True)
            thread.start()
            stack.callback(thread.join)
            stack.callback(data.shutdown)
        server.finished = OrderedDict()
        server.timeout = 0.4
        if on_ready:
            on_ready()
        while not draining:
            server.handle_request()
            if exchange is not None:
                exchange.pieces.expire()


if __name__ == "__main__":
    serve()
