"""Coordinator-side transport for a fixed deployment and a pinned query.

Only index GETs go to the coordinator. The signed data grants and encoded
partial replies live in memory for one attempt. Never persist a grant in
a receipt or print a failed request URL.
"""

import base64
import configparser
import fcntl
import http.client
import ipaddress
import json
import os
import ssl
import threading
from collections import Counter
from contextlib import contextmanager
from copy import copy
from pathlib import Path
from queue import Queue
from time import monotonic, monotonic_ns, sleep
from urllib.parse import urlsplit

from envelope import unpack
from exchange_wire import DUCK_SHA
from native import LostWorker, Partial
from r2_pages import check, digest, encode, hexword, integer
from ranged import Origin, time_left
from remote_worker import MAX_REQUEST, MAX_RESPONSE, RPC
from worker import decode

INVOKE = "/2015-03-31/functions/function/invocations"


def backoff(attempt, key):
    # A Service's old endpoint can still receive new connections during
    # scale-in. Back off inside the attempt deadline and stagger readers.
    integer(attempt, 1, 4)
    if attempt == 1:
        return 0.0
    return (0.30 + int(hexword(key)[:2], 16) / 2048) * (1 << (attempt - 2))


def signer(config):
    # Do not fall back to an ambient AWS profile or a machine identity.
    import boto3
    from botocore.config import Config

    settings = config["origin"]
    origin = Origin(settings)
    if origin.emulator:
        import io

        cfg = configparser.ConfigParser(interpolation=None)
        cfg.read_file(io.StringIO(Path(config["key_file"]).read_text()))
        pair = cfg[cfg.sections()[0] if cfg.sections() else "DEFAULT"]
        who, key = pair["aws_access_key_id"], pair["aws_secret_access_key"]
        check(who.startswith("EMULATOR"), "emulator-only keys required")
        region = "us-east-1"
    else:
        who, key = os.environ["ZERODUCK_R2_S3_ID"], os.environ["ZERODUCK_R2_S3_SECRET"]
        region = "auto"
    check(who and key, "missing explicit reader configuration")
    return boto3.client(
        "s3",
        region_name=region,
        endpoint_url="https://" + origin.authority,
        aws_access_key_id=who,
        aws_secret_access_key=key,
        config=Config(
            signature_version="s3v4",
            s3={"addressing_style": "path"},
            retries={"total_max_attempts": 1},
            proxies={},
        ),
        verify=config["ca_file"] if origin.emulator else True,
    )


class Indexed:
    ranges_only = True

    def __init__(self, config, run, *, client=None, account_index=None):
        self.origin = Origin(config["origin"])
        self.client = client if client is not None else signer(config)
        self.account_index = account_index
        self.run = hexword(run, 16)
        self.mode = "emulator" if self.origin.emulator else "R2"
        self.lock = threading.Lock()
        self.meter = {}

    def at_run(self, run):
        """Select another immutable prefix in the same bucket for one job.

        Share the signer, lock and transfer counters. The input pin can
        change the run identifier, never the configured origin or authority.
        """
        view=copy(self)
        view.run=hexword(run,16)
        return view

    def sign(self, obj, lo, hi, kind):
        return self.origin.sign(self.client, self.run, kind, obj, lo, hi, 240)

    def span(self, obj, lo, hi, kind):
        check(kind == "index", "the coordinator cannot fetch Parquet")
        end = min(monotonic() + 30, getattr(self, "read_deadline", float("inf")))
        time_left(end)
        if self.account_index is not None:
            self.account_index(hi - lo)
        begin = monotonic_ns()
        raw = self.origin.fetch(
            obj, lo, hi, self.run, kind, self.sign(obj, lo, hi, kind), end
        )
        self.account(kind, 1, len(raw), monotonic_ns() - begin)
        return raw

    def account(self, kind, gets, size, ns):
        with self.lock:
            self.meter.setdefault(kind, Counter()).update(
                get=gets,
                rx=size,
                ns=ns,
                tx=0,
                put=0,
                failed=0,
                missing=0,
                conflicts=0,
                retries=0,
            )

    def stats(self):
        with self.lock:
            return {k: dict(v) for k, v in self.meter.items()}


class Endpoint:
    def __init__(self, config, *, emulator):
        u = urlsplit(config["url"])
        check(
            not u.username
            and not u.password
            and not u.query
            and not u.fragment
            and u.hostname
            and u.path in ("/task", INVOKE),
            "unexpected worker URL",
        )
        local = emulator and u.hostname == "127.0.0.1"
        check(u.scheme == "https" or local and u.scheme == "http", "HTTPS required")
        self.conn = (
            http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
        )
        # A private deployment may supply its own worker trust root.
        # This never changes trust for object storage or other services.
        self.tls = {}
        if "ca_file" in config:
            check(u.scheme == "https" and u.path == "/task", "worker TLS required")
            self.tls["context"] = ssl.create_default_context(cafile=config["ca_file"])
        self.netloc, self.path = u.netloc, u.path
        if "route" in config:
            host, port = config["route"]
            ip = ipaddress.IPv4Address(host)
            check(
                local
                and u.scheme == "http"
                and ip.is_private
                and not ip.is_unspecified
                and not ip.is_link_local,
                "private emulator route only",
            )
            self.netloc = f"{ip}:{integer(port, 1, 65535)}"
        self.lease = None
        self.headers = {"Content-Type": "application/json", "Connection": "close"}
        if u.path == "/task":
            token = hexword(Path(config["token_file"]).read_text().strip())
            self.headers["Authorization"] = "Bearer " + token
        else:
            check(local, "runtime emulator must be local")
            if "lease_file" in config:
                self.lease = Path(config["lease_file"])

    @contextmanager
    def exclusive(self, end):
        if self.lease is None:
            yield
            return
        with self.lease.open("rb") as slot:
            while True:
                try:
                    fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    sleep(min(0.02, time_left(end)))
            yield

    def send(self, payload, end):
        with self.exclusive(end):
            return self._send(payload, end)

    def analytical(self, payload, end, cancel, *, receive=None):
        check(self.path == "/task", "analytical SQL requires a dedicated worker")
        return self._send(payload, end, cancel=cancel, receive=receive)

    def tracked(self, payload, end, ticket):
        check(self.path == "/task", "tracked attempts require a synchronous worker")
        return self._send(payload, end, ticket=hexword(ticket))

    def finished(self, ticket, end):
        check(self.path == "/task", "status requires a synchronous worker")
        request_body = encode({"ticket": hexword(ticket)})
        raw = self._send(request_body, end, status=True)
        check(
            raw
            in (
                encode({"ticket": ticket, "done": False}),
                encode({"ticket": ticket, "done": True}),
            ),
            "unbound worker status",
        )
        return json.loads(raw)["done"], len(request_body) + len(raw)

    def _send(self, payload, end, *, ticket=None, status=False, cancel=None, receive=None):
        check(0 < len(payload) <= MAX_REQUEST, "task message budget")
        conn = self.conn(self.netloc, timeout=time_left(end), **self.tls)
        cap = 128 if status else MAX_RESPONSE
        headers = self.headers if ticket is None else {**self.headers, "X-ZeroDuck-Ticket": ticket}
        registered = None
        response = None
        try:
            if cancel is not None:
                check(not cancel.is_set(), "analytical request cancelled")
            conn.request(
                "POST", "/finished" if status else self.path, body=payload, headers=headers
            )
            conn.sock.settimeout(time_left(end))
            if cancel is not None:
                registered = cancel.attach(conn.sock)
            response = conn.getresponse()
            if response.status in (429, 500, 502, 503, 504):
                raise LostWorker("worker unavailable")
            check(
                response.status == 200 and not response.getheader("X-Amz-Function-Error"),
                "worker request refused",
            )
            n = response.getheader("Content-Length")
            if receive is not None:
                check(
                    response.getheader("Content-Type") == "application/x-zeroduck-batches"
                    and n is None and not response.getheader("Transfer-Encoding")
                    and response.will_close,
                    "analytical stream type",
                )
                result = receive(response)
                time_left(end)
                return result
            if n is not None:
                integer(int(n), 1, cap)
            raw = response.read(cap + 1)
            check(
                len(raw) <= cap and (n is None or int(n) == len(raw)),
                "short or oversized reply",
            )
            time_left(end)
            return raw
        except (OSError, http.client.HTTPException) as exc:
            raise LostWorker("worker delivery lost") from exc
        finally:
            # http.client detaches a close-delimited response from conn.
            # Closing conn alone can strand a producer on a rejected frame.
            if response is not None:
                response.close()
            if registered is not None:
                cancel.detach(registered)
            conn.close()


def request(store, t, attempt, case, codec, ms):
    image = Partial.binary_sha if case is None else DUCK_SHA
    spec, items, _ = decode(t.payload, t.key, image)
    check(spec["number"] == t.number, "wrong task number")
    grants = [store.sign(obj, a, b, "data") for obj, _, _, _, blocks in items for a, b, _ in blocks]
    check(len(grants) == t.gets, "wrong span count")
    event = {
        "rpc": RPC,
        "key": t.key,
        "attempt": attempt,
        "run": store.run,
        "control": case,
        "timeout_ms": ms,
        "codec": codec,
        "payload": base64.b64encode(t.payload).decode("ascii"),
        "grants": grants,
    }
    body = encode(event)
    check(len(body) <= MAX_REQUEST, "oversized request")
    return body, image, spec["partial_limit"]


def verify(raw, t, attempt, image, limit, codec, *, partitions=False):
    check(0 < len(raw) <= MAX_RESPONSE, "unexpected worker response size")
    answer = json.loads(raw)
    if answer == {"rpc": RPC, "error": "retry"}:
        raise LostWorker("worker retry requested")
    check(
        type(answer) is dict
        and set(answer)
        == {
            "rpc",
            "receipt",
            "body",
            "image",
            "instance",
            "gets",
            "rx",
            "read_ns",
            "worker_ns",
        }
        and answer["rpc"] == RPC
        and answer["image"] == image,
        "worker refused task or returned wrong version",
    )
    receipt = answer["receipt"]
    check(
        type(receipt) is dict
        and set(receipt)
        == {"version", "key", "number", "attempt", "size", "sha", "stats", "usage", "stage"}
        and type(receipt["stats"]) is dict
        and type(receipt["usage"]) is dict
        and len(encode(receipt)) <= 3950,
        "unexpected receipt",
    )
    check(
        receipt["key"] == t.key
        and integer(receipt["attempt"]) == attempt
        and integer(receipt["number"]) == t.number
        and integer(receipt["size"], 0, limit) <= limit,
        "worker receipt identity",
    )
    check(
        integer(answer["gets"]) == t.gets and integer(answer["rx"]) == t.size,
        "wrong worker range totals",
    )
    integer(answer["read_ns"], 0, integer(answer["worker_ns"]))
    hexword(answer["instance"], 16)
    if partitions:
        return answer
    body = base64.b64decode(answer["body"], validate=True)
    return answer, body, unpack(body, receipt, codec)


def channel(config, *, emulator):
    if "function_arn" in config or "lambda_sdk" in config:
        from lambda_api import Invoke

        return Invoke(config, emulator=emulator)
    return Endpoint(config, emulator=emulator)


class PoolClient:
    def __init__(self, config, *, controls=False, allocation=None):
        self.controls = controls
        self.allocation = allocation
        workers = config["workers"]
        self.width = integer(len(workers), 1, 16)
        self.channels = (
            tuple(
                channel(entry, emulator=config["origin"]["mode"] == "emulator") for entry in workers
            )
            if allocation is None
            else allocation.pool.channels
        )
        check(len(self.channels) == self.width, "changed pool width")
        self.lock = threading.Lock()
        self.transfer = Counter()
        self.instances = set()
        self.busy = 0
        self.capacity = 16
        self.cooldown = {}
        self.limit(self.width)

    def limit(self, lanes):
        """Restrict a wave to the first N warm endpoints, even over many tasks."""
        with self.lock:
            check(not self.busy, "cannot resize an active wave")
            self.lanes = integer(lanes, 1, self.width)
            # Dispatch bounds the submitted tasks in a wave. A shared
            # coordinator lends actual endpoint slots across those waves.
            if self.allocation is not None:
                return
            self.free = Queue(maxsize=self.lanes)
            now = monotonic()
            ready = sorted(self.channels, key=lambda e: max(0, self.cooldown.get(e, 0) - now))
            for endpoint in ready[:lanes]:
                self.free.put(endpoint)

    def call(self, store, job, t, attempt, case, *, timeout, fault, codec, reply):
        check(
            job is None and reply is not None and (case is None or self.controls),
            "direct responses only",
        )
        start = monotonic_ns()
        end = monotonic() + min(180, timeout)
        pause = backoff(attempt, t.key)
        if pause:
            if pause >= time_left(end):
                raise TimeoutError("retry exceeds remaining time")
            sleep(pause)
            with self.lock:
                self.transfer.update(backoff_ns=round(pause * 1e9))
        endpoint = (
            self.free.get(timeout=time_left(end))
            if self.allocation is None
            else self.allocation.acquire(t.size, t.gets, end)
        )
        counted = lost = unconfirmed = False
        try:
            # Sign after any queueing. Time spent waiting for capacity must
            # reduce the remaining attempt time and never age an unused grant.
            payload, image, limit = request(
                store, t, attempt, case, codec, max(1, int(time_left(end) * 1000))
            )
            with self.lock:
                check(self.busy < self.lanes, "attempt exceeds concurrency limit")
                self.transfer.update(calls=1, request_bytes=len(payload))
                self.busy += 1
                counted = True
                self.transfer["peak_calls"] = max(self.busy, self.transfer["peak_calls"])
                self.transfer["max_request"] = max(len(payload), self.transfer["max_request"])
            unconfirmed = True
            if self.allocation is not None and self.allocation.pool.confirm_finished:
                raw = endpoint.tracked(payload, end, self.allocation.ticket(endpoint))
            else:
                raw = endpoint.send(payload, end)
            with self.lock:
                self.transfer.update(response_bytes=len(raw))
                self.transfer["max_response"] = max(len(raw), self.transfer["max_response"])
            answer, body, decoded = verify(raw, t, attempt, image, limit, codec)
            store.account("data", t.gets, t.size, answer["read_ns"])
            with self.lock:
                self.transfer.update(
                    accepted_reads=t.gets,
                    worker_ns=answer["worker_ns"],
                    span_ns=answer["read_ns"],
                    call_ns=monotonic_ns() - start,
                )
                if len(self.instances) < 64:
                    self.instances.add(answer["instance"])
            if fault == "drop-reply":
                raise LostWorker("lost complete result")
            unconfirmed = False
            time_left(end)
            reply(body, decoded)
            # Recompute the local checkpoint address on the exact envelope
            # that reply() just saved. The inner sha identifies raw bytes.
            return dict(answer["receipt"], state=digest(body))
        except LostWorker:
            lost = True
            with self.lock:
                self.transfer.update(lost=1)
                self.cooldown[endpoint] = monotonic() + 3
            raise
        finally:
            if counted:
                with self.lock:
                    self.busy -= 1
            if self.allocation is None:
                self.free.put_nowait(endpoint)
            else:
                self.allocation.release(endpoint, lost or unconfirmed)

    def summary(self):
        with self.lock:
            return dict(self.transfer, instances=len(self.instances))
