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
from qa_driver import Budget, fits_request, run
from qa_index import tasks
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
        if self.fault == "budget":
            return "x" * (1 << 20)  # over the entire grant before any GET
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

    def analytical(self, payload, end, cancel, *, receive=None):
        if receive is not None:
            def intercept(response):
                from qa_batches import COMMIT, HEADER

                original = response.read
                header = True
                kind = -1

                def read(n):
                    nonlocal header, kind
                    raw = original(n)
                    if header and len(raw) == HEADER.size:
                        kind, seq, size = HEADER.unpack(raw)
                        if seq == 1 and self.fault == "truncate":
                            return b""
                        if seq == 1 and self.fault == "duplicate":
                            return HEADER.pack(kind, 0, size)
                    elif not header and kind == COMMIT and self.fault == "stale":
                        body = json.loads(raw)
                        body["key"] = "0" * 64
                        raw = encode(body)
                    header = not header
                    return raw

                response.read = read
                return receive(response)

            return super().analytical(payload, end, cancel, receive=intercept)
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
            assert not job.is_alive(), ("worker stuck", self.fault)
        assert not self.failures, (self.fault, self.failures)


def streamed(root, folder, bundle):
    from qa_join import join

    sql = "SELECT id, COUNT(*) FROM sales GROUP BY 1 ORDER BY 1"
    expected = b"".join(f"{i},2\n".encode() for i in range(43691))
    lake = Local(folder / "objects")
    pin = bundle["streamed"]
    for fault in (None, "truncate", "duplicate", "stale"):
        origin = FakeOrigin(folder / "objects", fault)
        channels = [Link(fault), Link(fault)]
        with (
            TemporaryDirectory() as scratch,
            patch.object(remote_worker, "origin", lambda: origin),
            patch.object(remote_worker, "HERE", root),
            patch.dict(os.environ, ZERODUCK_PEER_DIR=scratch, ZD_CONTROLS="0"),
        ):
            try:
                data, stats = run(
                    root, origin, dict(pin, mode=origin.mode, run=origin.run), sql,
                    Budget(workers=2, exchange_mib=16), channels=channels, folder=scratch,
                )
            except ValueError as exc:
                assert fault and "analytical" in str(exc), (fault, exc)
            else:
                assert fault is None and data == expected
                assert stats["peak_inflight"] == stats["tasks"] == 2
                assert stats["partial_bytes"] == 43691 * 96 * 2
                assert stats["partial_frames"] == 130 and stats["peak_frame"] == 65472
                assert stats["request_bytes"] + stats["reply_bytes"] <= 16 << 20
                assert stats["worker_spill"] and stats["merge_spill"]
                assert stats["data_gets"] == len(origin.reads) == 2
                print("A06 two HTTP streams", {k: stats[k] for k in (
                    "data_bytes", "request_bytes", "reply_bytes", "partial_bytes", "partial_frames",
                    "worker_spill", "merge_spill")})
            finally:
                for client in channels:
                    client.finish()
            assert not list(Path(scratch).iterdir())
    # No-spill trial. Each result has one 64-byte key and three 32-byte measures.
    data, stats = run(root, lake, pin,
        "SELECT id,COUNT(*),SUM(id),MIN(id) FROM sales WHERE id < 28000 GROUP BY 1 ORDER BY 1",
        Budget(workers=2, groups=32768, scratch_mib=0))
    assert data == b"".join(f"{i},2,{2*i},{i}\n".encode() for i in range(28000))
    assert not stats["worker_spill"] and not stats["merge_spill"]
    assert stats["partial_bytes"] == 28000 * 160 * 2
    data, stats = join(root, lake, pin, bundle["lookup"],
        "SELECT id,COUNT(*) FROM sales JOIN keys ON id=fk GROUP BY 1 ORDER BY 1", Budget())
    assert data == expected and stats["partial_frames"] == 65
    print("A06 complete groups matched with and without spill and after a join")


def extended(root, folder, bundle):
    import csv
    import io
    from qa_boundaries import labels

    sql = "SELECT s, COUNT(*) FROM sales GROUP BY 1 ORDER BY 1"
    for local, kind in ((True, "labels"), (False, "labels"), (True, "uneven"), (False, "uneven")):
        pin = bundle[kind]
        expected = [[s, "12" if kind == "labels" else str(6 + (s == labels()[0]))]
                    for s in sorted(labels())]
        origin = FakeOrigin(folder / "objects", None)
        channels = [Link(None), Link(None)]
        with (
            TemporaryDirectory() as scratch,
            patch.object(remote_worker, "origin", lambda: origin),
            patch.object(remote_worker, "HERE", root),
            patch.dict(os.environ, ZERODUCK_PEER_DIR=scratch, ZD_CONTROLS="0"),
        ):
            try:
                data, stats = run(
                    root, origin.local if local else origin,
                    pin if local else dict(pin, mode=origin.mode, run=origin.run), sql,
                    Budget(workers=2, groups=2, exchange_mib=32),
                    channels=None if local else channels, folder=scratch,
                )
                assert list(csv.reader(io.StringIO(data.decode()))) == expected
                assert stats["peak_inflight"] == 2
                assert stats["partial_frames"] >= (4 if kind == "labels" else 3)
                assert stats["worker_spill"] and stats["merge_spill"]
                assert stats["request_bytes"] + stats["reply_bytes"] < 32 << 20
            finally:
                for client in channels:
                    client.finish()
            assert not list(Path(scratch).iterdir())
    print("A14 dictionary and plain labels survived uneven streams, deliberate collisions and both spills")


def exchange(root, folder):
    from qa_batches import HEADER, RAW, Sender
    from qa_native import FinalOutput

    bursts = []
    sender = Sender(bursts.append, monotonic() + 2, lambda: False, HEADER.size + 42)
    sender.send(RAW, bytes(42))
    try:
        sender.finish({})
    except ValueError as error:
        assert "exchange budget" in str(error)
    else:
        raise AssertionError("overdraft sent")
    assert len(bursts) == 1 and len(bursts[0]) == HEADER.size + 42

    # The same CSV payload as csv-8388609 in the three-engine comparison.
    # An uncompressed grant would refuse a highly compressible stream.
    pin = json.loads((folder / "answer.json").read_bytes())
    origin = FakeOrigin(folder / "objects", None)
    channel = Link(None)
    with (
        TemporaryDirectory() as scratch,
        patch.object(remote_worker, "origin", lambda: origin),
        patch.object(remote_worker, "HERE", root),
        patch.dict(os.environ, ZERODUCK_PEER_DIR=scratch, ZD_CONTROLS="0"),
    ):
        try:
            with FinalOutput(scratch) as stage:
                _, stats = run(root, origin, dict(pin, mode=origin.mode, run=origin.run),
                               "SELECT s FROM sales", Budget(workers=1, exchange_mib=1),
                               channels=[channel], folder=scratch, result=stage)
                expected = (b'"' + b"a" * 1021 + b'"\n') * 8191 + b'"' + b"a" * 1022 + b'"\n'
                assert stats["answer"] == digest(expected) and stats["output_spill"] == 1
                assert stats["partial_bytes"] > 9 << 20
                assert stats["request_bytes"] + stats["reply_bytes"] < 1 << 20
                print("A06 compressed local endpoint", {k: stats[k] for k in (
                    "request_bytes", "reply_bytes", "partial_bytes", "partial_frames", "output_spill")})
        finally:
            channel.finish()
        assert not list(Path(scratch).iterdir())


def joined_masks(*args, **kwargs):
    """Stress one assignment without changing bytes, rows, projections or grants.

    The current writer can already split this file at the mask boundary.
    A mask is not a per-request guarantee. Join the same groups back into
    a valid assignment to exercise the independent dispatch check.
    """
    source = list(tasks(*args, **kwargs))
    _, ref, tail, _, _ = source[0]
    counts, selected = [], []
    for _, obj, footer, rows, groups in source:
        assert ref == obj and isinstance(footer, list) and footer[0] == tail[0]
        assert footer[2] == len(counts) and footer[3] == 5
        selected.extend([len(counts) + j, columns] for j, columns in groups)
        counts.extend(rows)
    assert len(counts) == 5 and sum(len(c) for _, c in selected) == 1025
    yield [0, ref, tail, counts, selected]


def main(root, folder):
    bundle = json.loads((folder / "pins.json").read_bytes())
    streamed(root, folder, bundle)
    extended(root, folder, bundle)
    exchange(root, folder)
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
                if variant == "grants":
                    assert stats["data_gets"] == 1025 and stats["tasks"] == 2
                assert stats["request_bytes"] + stats["reply_bytes"] <= exchange * 1048576
                if "peak_frame" in case:
                    assert stats["peak_frame"] == case["peak_frame"]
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

    assert fits_request(128 << 10, 1023) and fits_request(128 << 10, 1024)
    assert not fits_request(128 << 10, 1025) and not fits_request(TASK_CAP, 1024)
    assert fits_request(TASK_CAP, 512)
    with patch("qa_driver.tasks", joined_masks):
        request("grants", bundle["grant_case"])
    request("nested", dict(sql="SELECT SUM(id),COUNT(opaque),SUM(tail) FROM sales",
                           types=["HUGEINT", "BIGINT", "HUGEINT"], rows=[[6, 2, 24]]))
    # A one MiB grant selects the streaming protocol, even on three
    # source rows. Each result row is one indivisible 65,600-byte frame.
    request("nested", dict(sql="SELECT " + ",".join(["id"] * 1025) + " FROM sales",
                           types=["BIGINT"] * 1025, rows=[[i] * 1025 for i in (1, 2, 3)],
                           peak_frame=1025 * 64), exchange=1)
    request("large_text", dict(sql="SELECT COUNT(*) FROM sales WHERE contains(s,'xyz')",
                               types=["BIGINT"], rows=[[1]]))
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
    request("clean", cases[0], exchange=8)
    request("clean", cases[0], exchange=1)
    request("clean", cases[0], exchange=1, fault="budget")
    for fault in ("plan", "key", "image", "sha", "rx", "gets", "blocked"):
        request("clean", cases[5], fault=fault)
    print(
        f"{total} endpoint answers matched. Exchange limits, stale replies, read receipts and peer loss checked"
    )
