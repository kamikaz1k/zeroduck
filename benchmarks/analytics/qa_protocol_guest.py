"""Failure and routing checks with the real analytical HTTP endpoint.

A socket pair and an in-memory grant verifier replace TLS and the provider.
No credentials, external hosts or object writes are needed.
"""

import http.client
import json
import os
import socket
import sys
import traceback
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Lock, Thread
from time import monotonic
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent.parent
sys.path[:0] = [
    str(HERE / p) for p in ("platforms", "elastic", "scatter", "remote_stream", "movielens")
]
import remote_worker
from endpoints import Endpoint
from pod import Worker
from qa_driver import Budget, run
from qa_oracle import compare, parse
from qa_worker import TASK_CAP, packed, unpacked
from r2_pages import Local, digest, encode

AUTH = "Bearer " + "a" * 64


class FakeOrigin:
    """Only the mirror study uses real TLS. These grants are test witnesses."""

    mode = "emulator"
    run = "f0" * 8

    def __init__(self, path, fault):
        self.local = Local(path)
        self.lock = Lock()
        self.reads = []
        self.fault = fault
        self.release = Event()
        self.waiting = Event()

    def span(self, obj, lo, hi, kind):
        assert kind == "index"
        return self.local.span(obj, lo, hi, kind)

    def sign(self, obj, lo, hi, kind):
        witness = digest(encode([obj.ref(), lo, hi, kind]))
        return (
            "X-Amz-SignedHeaders=host%3Bif-match%3Brange&X-Amz-Algorithm=AWS4-HMAC-SHA256"
            "&X-Amz-Signature=" + witness
        )

    def fetch(self, obj, lo, hi, run, kind, query, end, *, task):
        assert kind == "data" and run == self.run and self.sign(obj, lo, hi, kind) == query
        with self.lock:
            self.reads.append((obj, lo, hi))
            first = len(self.reads) == 1
        if self.fault == "blocked":
            if first:
                self.waiting.set()
                # A GET already in flight can finish after the coordinator
                # has stopped. It must not trigger the next range request.
                if not self.release.wait(6):
                    raise TimeoutError("coordinator failed to cancel the other request")
            else:
                assert self.waiting.wait(2)
                raise ValueError("one worker lost")
        return self.local.span(obj, lo, hi, kind)


class Link(Endpoint):
    def __init__(self, fault):
        self.fault = fault
        self.threads = []
        self.failures = []
        self.netloc, self.path, self.tls = "local", "/task", {}
        self.headers = {"Authorization": AUTH, "Connection": "close"}

    def conn(self, host, timeout):
        client, peer = socket.socketpair()
        server = SimpleNamespace(auth=AUTH.encode(), finished={})

        def serve():
            try:
                with peer:
                    Worker(peer, ("127.0.0.1", 1), server)
            except BaseException:  # noqa: BLE001 - surface all worker failures in finish()
                self.failures.append(traceback.format_exc())

        t = Thread(target=serve, daemon=True)
        self.threads.append(t)
        t.start()
        connection = http.client.HTTPConnection(host, timeout=timeout)
        connection.sock = client
        client.settimeout(timeout)
        return connection

    def analytical(self, payload, end, cancel):
        if self.fault == "plan":
            event = json.loads(payload)
            settings = json.loads(unpacked(event["payload"], TASK_CAP))
            settings["plan"] = "0" * 64
            event["payload"] = packed(encode(settings))
            payload = encode(event)
        raw = super().analytical(payload, end, cancel)
        if self.fault in ("key", "image", "sha", "rx", "gets"):
            reply = json.loads(raw)
            if self.fault in ("rx", "gets"):
                reply[self.fault] += 1
            else:
                reply[self.fault] = "0" * 64
            raw = encode(reply)
        return raw

    def finish(self):
        for job in self.threads:
            job.join(timeout=4)
            assert not job.is_alive()
        assert not self.failures, (self.fault, self.failures)


def main(root, folder):
    bundle = json.loads((folder / "pins.json").read_bytes())
    cases = bundle["cases"]
    total = 0

    def request(variant, case, *, full=False, fault=None, exchange=512):
        nonlocal total
        origin = FakeOrigin(folder / "objects", fault)
        pin = dict(bundle[variant], mode=origin.mode, run=origin.run)
        channels = [Link(fault), Link(fault)]
        with (
            TemporaryDirectory() as scratch,
            patch.object(remote_worker, "origin", lambda: origin),
            patch.object(remote_worker, "HERE", root),
            patch.dict(os.environ, ZERODUCK_PEER_DIR=scratch, ZD_CONTROLS="0"),
        ):
            begin = monotonic()
            try:
                data, stats = run(
                    root,
                    origin,
                    pin,
                    case["sql"],
                    Budget(workers=2, groups=32, exchange_mib=exchange),
                    channels=channels,
                    no_index=full,
                    folder=scratch,
                )
            except ValueError as exc:
                if not fault:
                    raise
                assert ("exchange budget" if fault == "budget" else "analytical") in str(exc), exc
            else:
                assert not fault, fault
                compare(parse(data, case["types"]), case)
                assert stats["data_gets"] == len(origin.reads) == len(set(origin.reads))
                assert stats["request_bytes"] + stats["reply_bytes"] <= exchange * 1048576
                if exchange == 12:
                    assert stats["tasks"] > 1 and stats["peak_inflight"] == 1
                total += 1
            finally:
                origin.release.set()
                for client in channels:
                    client.finish()
            if fault in ("plan", "budget"):
                assert not origin.reads
            if fault == "budget":
                assert all(not client.threads for client in channels)
            if fault == "blocked":
                assert origin.waiting.is_set() and len(origin.reads) == 2, len(origin.reads)
                assert monotonic() - begin < 5, "blocked until storage deadline"
            assert not list(Path(scratch).iterdir()), "leaked scratch"

    for case in cases:
        request("clean", case)
        request("clean", case, full=True)
    # Exercise the endpoint framing as well as the local scan. Keep the
    # origin fake so these checks require no credentials or external reads.
    codecs = json.loads((folder / "codecs.json").read_bytes())
    bundle["codecs"] = codecs["pin"]
    for case in codecs["cases"]:
        request("codecs", case)
        request("codecs", case, full=True)
    for variant in ("forced", "unknown"):
        for index in (0, 2, 5):
            request(variant, cases[index])
    # A call reserves 8,900,000 bytes before dispatch. The unused part
    # must return to this query's budget so later tasks can still start.
    request("clean", cases[0], exchange=12)
    request("clean", cases[0], exchange=8, fault="budget")
    for fault in ("plan", "key", "image", "sha", "rx", "gets", "blocked"):
        request("clean", cases[5], fault=fault)
    print(
        f"{total} endpoint answers matched. Exchange limits, stale replies, read receipts and peer loss checked"
    )
