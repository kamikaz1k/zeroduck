"""Single bounded analytical task. Receives only short-lived GET grants."""

from __future__ import annotations

import base64
import hashlib
import json
import tempfile
import zlib
from pathlib import Path
from time import monotonic_ns

from qa_index import spans, stream_single
from qa_native import Stream, bind, remaining, verify
from qa_wire import COLUMN, FRAME, PAGE, frame, routing, schema, single_size
from r2_pages import MIB, check, digest, encode, hexword, integer

RPC = "ZQW1"
TASK_CAP = 1024 * 1024
GRANT_CAP = 1024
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


def send_single(scan, task, ids, reads, fetch, check_live):
    """Send a large one-row frame without retaining the frame or a full column.

    The binding, page geometry, grants and combined arena size were checked
    in spans(). The native reader waits for a complete frame, so no row
    can execute after an interrupted range or an inconsistent digest.
    """
    [(j, columns)] = task[4]
    check(task[3][j] == 1, "large scan needs one row")
    scan.send(FRAME.pack(single_size(columns)[0], 1))
    pos = 0
    for field, part in zip(ids, columns, strict=True):
        lo, hi, stamp, optional, codec, pages = part[:6]
        scan.send(COLUMN.pack(field, optional, len(pages)))
        full, *parts = stamp if isinstance(stamp, list) else [stamp]
        combined = hashlib.sha256() if parts else None
        view, cursor, seq = memoryview(b""), lo, 0
        for header, size, plain, count, kind in pages:
            scan.send(PAGE.pack(size, plain, count, kind, codec, 0))
            while header or size:
                if not view:
                    check_live()
                    obj, start, stop = reads[pos]
                    check(start == cursor and start < stop <= hi, "large column range")
                    view = memoryview(fetch(obj, start, stop, pos))
                    expected = parts[seq] if parts else full
                    check(len(view) == stop - start and digest(view) == expected,
                          "large range checksum mismatch")
                    if combined is not None:
                        combined.update(view)
                        if stop == hi:
                            check(combined.hexdigest() == full, "whole column checksum mismatch")
                    pos += 1
                    seq += 1
                    cursor = stop
                skip = min(header, len(view))
                header -= skip
                view = view[skip:]
                take = min(size, len(view))
                if take:
                    scan.send(view[:take])
                    size -= take
                    view = view[take:]
        check(cursor == hi and not view, "large column length")
    check(pos == len(reads), "unconsumed large read grants")


def read_groups(task, ids, reads, fetch):
    pos = 0
    for j, parts in task[4]:
        columns = []
        end = 0
        for field, part in zip(ids, parts, strict=True):
            lo, hi, expected = part[:3]
            if len(part) == 7:
                obj, start, stop = reads[pos]
                check(obj.ref() == part[6] and (start, stop) == (0, hi), "presence grant")
                piece = fetch(obj, start, stop, pos)
                check(len(piece) == hi and digest(piece) == expected, "presence checksum mismatch")
                columns.append((field, part[:6], piece))
                pos += 1
                end = 0
                continue
            if lo >= end:
                obj, start, end = reads[pos]
                check(start == lo, "range start")
                view = memoryview(fetch(obj, start, end, pos))
                check(len(view) == end - start, "range length")
                pos += 1
            if hi > end:
                # A single 12 MiB task spans at most two 8 MiB grants
                # per contiguous extent. Verify the original chunk only
                # after both ranges have arrived.
                obj2, mid, stop = reads[pos]
                check(obj2 == obj and mid == end and hi <= stop <= start + 12 * MIB,
                      "continuation range")
                suffix = fetch(obj, mid, stop, pos)
                check(len(suffix) == stop - mid, "continuation length")
                view = memoryview(b"".join((view, suffix)))
                end = stop
                pos += 1
            check(start <= lo < hi <= end, "range coverage")
            piece = view[lo - start : hi - start]
            check(digest(piece) == (expected[0] if isinstance(expected, list) else expected),
                  "column checksum mismatch")
            columns.append((field, part, piece))
        yield j, task[3][j], columns
    check(pos == len(reads), "unconsumed read grants")


def execute(root, settings, fetch, work, deadline, *, controls=False, cancelled=None, emit=None,
            scratch_limit=48 * MIB):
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
    control = settings["control"]
    reads = spans(task, ids, settings["definition"][1])
    if control is not None:
        check(not stream_single(task), "control cannot stream one large row")
        check(all(len(c) == 6 for _, group in task[4] for c in group), "control cannot read presence chunks")
    capacity = integer(settings["capacity"], 2, 32768)
    # Only an in-process caller can expand this cap. Never trust a task
    # description to increase the service's own deployment allowance.
    disk = integer(settings["scratch"], 0, scratch_limit)
    budget = integer(settings["output"], 1, PARTIAL_CAP if emit is None else 1 << 60)
    check(control is None or controls, "lab control disabled")
    check(control is None or emit is None, "stream requires native worker")

    def check_live():
        remaining(deadline)
        check(not cancelled or not cancelled(), "scan cancelled")

    def groups():
        for group in read_groups(task, ids, reads, fetch):
            check_live()
            yield group

    stage = labels = 0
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
            emit=emit,
        ) as scan:
            if stream_single(task):
                send_single(scan, task, ids, reads, fetch, check_live)
            else:
                for _, rows, columns in groups():
                    scan.send(frame(rows, columns))
            data = scan.finish()
            spill = scan.spill
            labels = scan.label_spill
    else:
        from qa_control import partial

        data, spill, stage = partial(root, work, settings, groups(), deadline, cancelled)
    check(len(data) <= budget and 0 <= spill <= disk, "worker answer budget")
    remaining(deadline)
    return data, spill, labels, stage, reads


def respond(event, origin, work, deadline, root, controls, cancelled, *, write=None):
    from qa_batches import RPC as STREAM_RPC, Sender
    from ranged import TaskRanges, grant
    from remote_worker import MAX_REQUEST, MAX_RESPONSE

    start = monotonic_ns()
    check(
        type(event) is dict
        and set(event) == ({"rpc", "payload", "nonce", "number", "run", "grants", "timeout_ms"}
                           | ({"wire"} if write is not None else set()))
        and event["rpc"] == (STREAM_RPC if write is not None else RPC)
        and len(encode(event)) <= MAX_REQUEST,
        "analytical request",
    )
    hexword(event["nonce"], 32)
    integer(event["number"])
    run = hexword(event["run"], 16)
    settings = json.loads(unpacked(event["payload"], TASK_CAP))
    grants = event["grants"]
    check(type(grants) is list and len(grants) <= GRANT_CAP, "grant count")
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

        sender = (Sender(write, deadline, cancelled, integer(event["wire"], 1, 1 << 60))
                  if write is not None else None)
        data, spill, labels, stage, reads = execute(
            root, settings, fetch, Path(d), deadline, controls=controls, cancelled=cancelled,
            emit=sender.partial if sender else None,
        )
        check(len(reads) == len(grants) and not cancelled(), "grant mismatch or cancellation")
        body = {
            "rpc": event["rpc"],
            "key": digest(encode(event)),
            "image": settings["image"],
            "gets": len(reads),
            "rx": size,
            "read_ns": elapsed,
            "opens": session.opens,
            "spill": spill,
            "label_spill": labels,
            "stage": stage,
            "worker_ns": monotonic_ns() - start,
        }
    # Cleanup must succeed before the stream can commit.
    if sender:
        sender.finish(body)
        return {}
    body.update(sha=digest(data), body=packed(data))
    check(len(encode(body)) <= MAX_RESPONSE, "analytical response limit")
    return body
