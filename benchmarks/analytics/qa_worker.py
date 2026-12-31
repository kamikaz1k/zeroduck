"""Single bounded analytical task. Receives only short-lived GET grants."""

from __future__ import annotations

import base64
import json
import tempfile
import zlib
from pathlib import Path
from time import monotonic_ns

from qa_index import spans
from qa_native import Stream, bind, remaining, verify
from qa_wire import frame, routing, schema
from r2_pages import MIB, check, digest, encode, hexword, integer

RPC = "ZQW1"
TASK_CAP = 1024 * 1024
PARTIAL_CAP = 4 * MIB


def packed(raw):
    return base64.b64encode(zlib.compress(raw, 1)).decode("ascii")


def unpacked(body, cap):
    z = zlib.decompressobj()
    raw = z.decompress(base64.b64decode(body, validate=True), cap + 1)
    check(
        len(raw) <= cap and z.eof and not z.unused_data and not z.unconsumed_tail,
        "analytical envelope size",
    )
    return raw


def read_groups(task, ids, reads, fetch):
    pos = 0
    for j, parts in task[4]:
        columns = []
        end = 0
        for field, part in zip(ids, parts, strict=True):
            lo, hi, expected = part[:3]
            if lo >= end:
                obj, start, end = reads[pos]
                check(start == lo, "range start")
                view = memoryview(fetch(obj, start, end, pos))
                check(len(view) == end - start, "range length")
                pos += 1
            check(start <= lo < hi <= end, "range coverage")
            piece = view[lo - start : hi - start]
            check(digest(piece) == expected, "column checksum mismatch")
            columns.append((field, part, piece))
        yield j, task[3][j], columns
    check(pos == len(reads), "unconsumed read grants")


def execute(root, settings, fetch, work, deadline, *, controls=False, cancelled=None):
    remaining(deadline)
    check(
        type(settings) is dict
        and set(settings)
        == {
            "image",
            "definition",
            "field",
            "plan",
            "task",
            "capacity",
            "scratch",
            "output",
            "sql",
            "control",
        },
        "assignment shape",
    )
    check(settings["image"] == verify(root), "worker image mismatch")
    header = schema(*settings["definition"], settings["field"])
    # A worker never executes plan bytes supplied by the caller.
    plan = bind(root, header, settings["sql"], deadline)
    check(digest(plan) == settings["plan"], "different worker binding")
    ids, _ = routing(plan)
    task = settings["task"]
    reads = spans(task, ids)
    capacity = integer(settings["capacity"], 2, 32768)
    disk = integer(settings["scratch"], 0, 48 * MIB)
    budget = integer(settings["output"], 1, PARTIAL_CAP)
    control = settings["control"]
    check(control is None or controls, "lab control disabled")

    def groups():
        for group in read_groups(task, ids, reads, fetch):
            remaining(deadline)
            check(not cancelled or not cancelled(), "scan cancelled")
            yield group

    stage = 0
    check(not cancelled or not cancelled(), "query cancelled")
    if control is None:
        with Stream(
            root,
            plan,
            1,
            capacity=capacity,
            scratch=disk,
            output=budget,
            folder=work,
            deadline=deadline,
            cancelled=cancelled,
        ) as scan:
            for _, rows, columns in groups():
                scan.send(frame(rows, columns))
            data = scan.finish()
            spill = scan.spill
    else:
        from qa_control import partial

        data, spill, stage = partial(root, work, settings, groups(), deadline, cancelled)
    check(len(data) <= budget and 0 <= spill <= disk, "worker answer budget")
    remaining(deadline)
    return data, spill, stage, reads


def respond(event, origin, work, deadline, root, controls, cancelled):
    from ranged import TaskRanges, grant
    from remote_worker import MAX_REQUEST, MAX_RESPONSE

    start = monotonic_ns()
    check(
        type(event) is dict
        and set(event) == {"rpc", "payload", "nonce", "number", "run", "grants", "timeout_ms"}
        and event["rpc"] == RPC
        and len(encode(event)) <= MAX_REQUEST,
        "analytical request",
    )
    hexword(event["nonce"], 32)
    integer(event["number"])
    run = hexword(event["run"], 16)
    settings = json.loads(unpacked(event["payload"], TASK_CAP))
    grants = event["grants"]
    check(type(grants) is list and len(grants) <= 1024, "grant count")
    for query in grants:
        grant(query)
    size = elapsed = 0

    with TaskRanges(origin, True) as session, tempfile.TemporaryDirectory(dir=work) as d:

        def fetch(obj, a, b, i):
            nonlocal size, elapsed
            check(not cancelled(), "query cancelled")
            before = monotonic_ns()
            body = session.fetch(obj, a, b, run, "data", grants[i], deadline)
            elapsed += monotonic_ns() - before
            size += len(body)
            return body

        data, spill, stage, reads = execute(
            root, settings, fetch, Path(d), deadline, controls=controls, cancelled=cancelled
        )
        check(len(reads) == len(grants) and not cancelled(), "grant mismatch or cancellation")
        body = {
            "rpc": RPC,
            "key": digest(encode(event)),
            "image": settings["image"],
            "sha": digest(data),
            "body": packed(data),
            "gets": len(reads),
            "rx": size,
            "read_ns": elapsed,
            "opens": session.opens,
            "spill": spill,
            "stage": stage,
            "worker_ns": monotonic_ns() - start,
        }
        check(len(encode(body)) <= MAX_RESPONSE, "analytical response limit")
        return body
