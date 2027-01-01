"""Direct replies for Lambda's runtime API and an HTTP pod. No bucket writes."""

import base64
import http.client
import json
import os
from copy import copy
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, monotonic_ns

from entry import invoke
from envelope import pack
from native import LostWorker, Partial
from r2_pages import MIB, check, encode, hexword, integer
from ranged import Origin, grant, time_left
from scatter_limits import MAX_ATTEMPTS, VERSION
from worker import decode, execute

HERE = Path(__file__).resolve().parent
# Bound serialized JSON including base64, the frame header and receipt.
# Leave room below the 6 MB synchronous Lambda limit for serialization.
MAX_REQUEST = 3_000_000
MAX_RESPONSE = 5_900_000
SCRATCH = 320 * MIB
RPC = "ZDN1"
INSTANCE = os.urandom(8).hex()


def unpack_request(event, image):
    check(
        type(event) is dict
        and set(event)
        == {
            "rpc",
            "key",
            "attempt",
            "payload",
            "run",
            "grants",
            "codec",
            "control",
            "timeout_ms",
        }
        and event["rpc"] == RPC,
        "request version",
    )
    check(
        len(encode(event)) <= MAX_REQUEST and event["codec"] in ("raw", "zlib1"),
        "request limit",
    )
    key = hexword(event["key"])
    integer(event["attempt"], 1, MAX_ATTEMPTS)
    integer(event["timeout_ms"], 1, 300000)
    hexword(event["run"], 16)
    body = base64.b64decode(event["payload"], validate=True)
    spec, items, stage = decode(body, key, image)
    check(
        spec["groups"] <= 131072
        and spec["scratch"] <= 48
        and spec["partial_limit"] <= 8 * MIB,
        "worker resource limit",
    )
    check(stage <= 4096 * MIB, "logical stage limit")
    spans = [(obj, a, b) for obj, _, _, _, blocks in items for a, b, _ in blocks]
    check(
        type(event["grants"]) is list and len(event["grants"]) == len(spans),
        "grant count",
    )
    for q in event["grants"]:
        grant(q)
    needed = (
        sum(hi - lo + 8192 for _, lo, hi in spans)
        + len(items) * 73728
        + spec["scratch"] * MIB
    )
    needed += spec["partial_limit"] + 8 * MIB
    check(needed <= SCRATCH, "worker scratch budget")
    return body, spans, needed


class Direct:
    """The immutable task and its short-lived read grants arrive together."""

    def __init__(self, event, origin, end, image, sink=None):
        self.sink = sink
        self.body, self.spans, self.needed = unpack_request(event, image)
        self.event, self.origin, self.end = event, origin, end
        self.result = None
        self.pos = self.rx = self.io_ns = 0

    def fetch(self, key):
        check(self.event["key"] == key, "wrong task")
        return self.body

    def span(self, obj, a, b, kind):
        check(
            kind == "data"
            and self.pos < len(self.spans)
            and self.spans[self.pos] == (obj, a, b),
            "outside assignment",
        )
        start = monotonic_ns()
        data = self.origin.fetch(
            obj, a, b, self.event["run"], kind, self.event["grants"][self.pos], self.end
        )
        self.io_ns += monotonic_ns() - start
        self.pos += 1
        self.rx += len(data)
        return data

    def put(self, path, receipt, guard):
        # The entry protocol calls put on the reply sink. This sink is RAM.
        guard()
        check(
            self.pos == len(self.spans) and self.result is None,
            "incomplete or duplicate reply",
        )
        if self.sink is not None:
            self.result = self.sink(path, receipt, guard, self.body)
            return
        body = pack(path.read_bytes(), receipt, self.event["codec"])
        check(4 * ((len(body) + 2) // 3) < MAX_RESPONSE, "reply will not fit")
        self.result = base64.b64encode(body).decode("ascii")


@lru_cache(maxsize=1)
def control_binary(here):
    # The benchmark image is mounted read-only. Validate the 72 MiB
    # comparison executable at process cold start, never once per task.
    from duck_control import Duck
    from exchange_wire import DUCK_SHA

    db = Duck(here, here / "duckdb", None)
    check(db.image == DUCK_SHA, "unexpected reference image")
    return db


def run(
    event,
    origin,
    work,
    deadline,
    *,
    here=HERE,
    controls=False,
    cancel=lambda: False,
    sink=None,
):
    start = monotonic_ns()
    control = event["control"]
    db = None
    if control is not None:
        check(
            controls
            and isinstance(control, list)
            and (len(control) == 3 or len(control) == 4 and sink is not None),
            "control disabled",
        )
        from cases import Case

        k, group, limit = control[:3]
        integer(k, -(1 << 31), (1 << 31) - 1)
        check(type(group) is bool, "group mode")
        integer(limit, 0, 1 << 31)
        db = copy(control_binary(here))
        db.case = Case(*control)
        check(db.case.control == control, "noncanonical benchmark projection")
        if db.case.column == "value_count":
            from peer_control import ValueControl

            db = ValueControl(db)
    image = Partial.binary_sha if db is None else db.image
    store = Direct(event, origin, deadline, image, sink)
    fs = os.statvfs(work)
    check(fs.f_bavail * fs.f_frsize >= store.needed, "insufficient worker space")

    def cancelled():
        return monotonic() >= deadline or cancel()

    if db is None:
        meta = {"version": VERSION, "key": event["key"], "attempt": event["attempt"]}
        receipt = invoke(meta, store, here, scratch=work, cancelled=cancelled)
    else:
        with TemporaryDirectory(dir=work) as d:
            out = Path(d) / "body"
            receipt = json.loads(
                execute(
                    db,
                    store,
                    store.fetch(event["key"]),
                    event["key"],
                    event["attempt"],
                    out,
                )
            )
            store.put(out, receipt, lambda: time_left(deadline))
    check(not cancelled() and store.result is not None, "task expired")
    response = {
        "rpc": RPC,
        "receipt": receipt,
        "body": store.result,
        "image": image,
        "instance": INSTANCE,
        "gets": store.pos,
        "rx": store.rx,
        "read_ns": store.io_ns,
        "worker_ns": monotonic_ns() - start,
    }
    check(len(encode(response)) <= MAX_RESPONSE, "wire response limit")
    return response


@lru_cache(maxsize=1)
def origin():
    # No long-lived bucket access keys or task-chosen destinations.
    return Origin(json.loads(os.environ["ZD_ORIGIN"]))


def handler(event, context):
    try:
        grace_ms = 500
        ms = min(
            integer(event["timeout_ms"], 1, 300000),
            context.get_remaining_time_in_millis() - grace_ms,
        )
        if ms <= 0:
            raise TimeoutError("no time remaining")
        if event.get("rpc") in ("ZQW1", "ZQW2"):
            from qa_worker import respond

            disconnected = getattr(context, "disconnected", lambda: False)
            return respond(
                event, origin(), Path(os.environ.get("ZERODUCK_PEER_DIR", "/tmp")),
                monotonic() + ms / 1000, HERE,
                os.environ.get("ZD_CONTROLS") == "1",
                lambda: context.get_remaining_time_in_millis() <= grace_ms or disconnected(),
                write=getattr(context, "batch_write", None),
            )
        return run(
            event,
            origin(),
            Path("/tmp"),
            monotonic() + ms / 1000,
            controls=os.environ.get("ZD_CONTROLS") == "1",
            cancel=lambda: context.get_remaining_time_in_millis() <= grace_ms,
        )
    except (TimeoutError, ConnectionError, http.client.HTTPException, LostWorker):
        return {"rpc": RPC, "error": "retry"}
    except Exception:  # noqa: BLE001 - never reflect worker inputs to the caller
        # Errors must not echo the event, SQL, worker grants or object paths.
        return {"rpc": RPC, "error": "refused"}
