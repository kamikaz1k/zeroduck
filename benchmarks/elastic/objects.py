"""Private R2 exchange. Track request and response body bytes at the binding.

Each job is identified by the hash of its exact, immutable definition. Only
its control head supports replacement. Reading back *the intended bytes*
resolves a lost PUT acknowledgement. A missing key never implies success.
"""

import os
import threading
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from http.client import HTTPConnection, HTTPException

from r2_pages import GROUP_CAP, MIB, PACKED, Blob, check, digest, hexword, integer

CAP = {"job": 16384, "head": 16384, "page": 65536, "task": 1000000, "part": 8 * MIB + 37}
_deadline = ContextVar("worker_deadline", default=None)


@contextmanager
def deadline_at(t):
    """A worker waiting on the relay and its HTTP range share a deadline."""
    token = _deadline.set(t)
    try:
        yield
    finally:
        _deadline.reset(token)


def time_left(limit):
    end = _deadline.get()
    if end is None:
        return limit
    left = end - time.monotonic()
    if left <= 0:
        raise TimeoutError("worker transfer deadline")
    return min(limit, left)


class Conflict(RuntimeError):
    """A conditional write lost to a different value. Stop this owner."""


class Store:
    def __init__(
        self, endpoint, run, *, timeout=18, tries=3, max_mib=6144, max_calls=32768, ranges_only=True
    ):
        self.endpoint = endpoint
        self.run = hexword(run, 16)
        self.mode = endpoint.mode
        self.ranges_only = ranges_only
        self.timeout = timeout
        self.tries = integer(tries, 1, 4)
        self.lock = threading.Lock()
        self.remaining = integer(max_mib, 1) * MIB
        self.calls = integer(max_calls, 1)
        self.meter = defaultdict(Counter)

    def stats(self):
        with self.lock:
            return {k: dict(v) for k, v in self.meter.items()}

    def _call(self, kind, path, cap, *, body=None, match=None, span=None):
        if self.ranges_only:
            check(
                kind in ("data", "index") and span is not None and body is None and match is not None,
                "read-only R2 permits only pinned data and index ranges",
            )
        verb = "PUT" if body is not None else "GET"
        headers = dict(self.endpoint.headers)
        if body is not None:
            headers["X-SHA256"] = digest(body)
        if match is not None:
            headers["If-Match"] = match
        if span:
            lo, hi, obj = span
            headers["Range"] = f"bytes={lo}-{hi - 1}"
        for trial in range(self.tries):
            budget = time_left(self.timeout)
            start = time.monotonic_ns()
            cost = len(body) if body is not None else cap
            with self.lock:
                check(self.remaining >= cost and self.calls > 0, "exchange request or byte limit")
                self.remaining -= cost
                self.calls -= 1
            code = rx = tx = 0
            ok = False
            conn = HTTPConnection("127.0.0.1", self.endpoint.port, timeout=budget)
            try:
                tx = len(body or b"")
                conn.request(verb, "/" + path, body=body, headers=headers)
                sock = conn.sock
                sock.settimeout(time_left(self.timeout))
                r = conn.getresponse()
                code = r.status
                if code == 412 and body is not None:
                    raise Conflict("conditional write refused")
                if code == 404:
                    raise FileNotFoundError("missing " + kind)
                if code not in (429, 500, 502, 503, 504):
                    check(
                        code == (201 if body is not None else 206 if span else 200), f"{kind} status {code}"
                    )
                    record = Blob(r.getheader("X-Source"), int(r.getheader("X-Size")), r.getheader("ETag"))
                    check(r.getheader("X-Storage") == self.mode, "backend mismatch")
                    if span:
                        check(
                            record == obj
                            and r.getheader("Content-Range") == f"bytes {lo}-{hi - 1}/{obj.size}",
                            "range mismatch",
                        )
                    else:
                        check(record.size <= cap, "oversize object")
                    if body is not None:
                        n = 0
                        check(
                            record.sha == headers["X-SHA256"] and record.size == len(body),
                            "wrong acknowledgement",
                        )
                    else:
                        n = cap if span else record.size
                    check(r.getheader("Content-Length") in (None, str(n)), "unexpected body size")
                    buf = bytearray()
                    while rx <= n and not r.isclosed():
                        if not r.will_close:
                            sock.settimeout(time_left(self.timeout))
                        else:
                            time_left(self.timeout)
                        chunk = r.read1(min(65536, n + 1 - rx))
                        if not chunk:
                            break
                        buf.extend(chunk)
                        rx += len(chunk)
                    raw = bytes(buf)
                    time_left(self.timeout)
                    check(rx == n, "short or oversized body")
                    if not span and body is None:
                        check(digest(raw) == record.sha, "response checksum")
                    ok = True
                    return record.tag, raw
            except FileNotFoundError:
                raise
            except (OSError, HTTPException) as e:
                rx += len(getattr(e, "partial", b""))
                time_left(self.timeout)
                if trial + 1 == self.tries:
                    raise RuntimeError("exchange transport interrupted") from e
            finally:
                conn.close()
                with self.lock:
                    # Charge failed attempts conservatively against the quota.
                    if ok:
                        self.remaining += cost - rx - tx
                    self.meter[kind].update(
                        get=int(verb == "GET"),
                        put=int(verb == "PUT"),
                        rx=rx,
                        tx=tx,
                        ns=time.monotonic_ns() - start,
                        retries=int(trial > 0),
                        failed=int(not ok and code != 404),
                        conflicts=int(code == 412),
                        missing=int(code == 404),
                    )
            if trial + 1 < self.tries:
                time.sleep(time_left(0.25 * 2**trial))
        raise RuntimeError("exchange retry budget exhausted")

    def span(self, obj, lo, hi, kind):
        check(kind in ("data", "index"), "input type")
        check(
            0 <= lo < hi <= obj.size and hi - lo <= (PACKED if kind == "index" else GROUP_CAP),
            "range outside budget",
        )
        suffix = "idx" if kind == "index" else "parquet"
        path = f"iceberg-a1/{self.run}/{kind}/{obj.sha}.{suffix}"
        return self._call(kind, path, hi - lo, match=obj.tag, span=(lo, hi, obj))[1]

    def path(self, job, kind, key):
        check(kind in CAP, "exchange object type")
        if kind in ("head", "job"):
            check(key is None, "unexpected content key")
            suffix = kind
        else:
            suffix = kind + "/" + hexword(key)
        return f"exchange-v1/{self.run}/{hexword(job)}/{suffix}"

    def get(self, job, kind, key=None):
        tag, raw = self._call(kind, self.path(job, kind, key), CAP[kind])
        if kind != "head":
            check(digest(raw) == (job if kind == "job" else key), "changed content identity")
        return tag, raw

    def put(self, job, kind, raw, *, match=None):
        check(type(raw) is bytes and 0 < len(raw) <= CAP[kind], "exchange object size")
        check(match is None or kind == "head", "replacing immutable object")
        sha = digest(raw)
        check(kind != "job" or sha == job, "wrong job identity")
        key = None if kind in ("job", "head") else sha
        try:
            return self._call(kind, self.path(job, kind, key), CAP[kind], body=raw, match=match)[0]
        except Conflict:
            tag, seen = self.get(job, kind, key)
            if seen != raw:
                raise
            return tag


@contextmanager
def binding(run, *, ranges_only=True):
    from r2_private import bridge

    with bridge(
        os.environ["ZERODUCK_R2_BUCKET"],
        census=True,
        iceberg=run,
        exchange=not ranges_only,
        ranges_only=ranges_only,
    ) as (ep, _, _, _):
        check(ep.mode == "R2", "private R2 required")
        yield ep
