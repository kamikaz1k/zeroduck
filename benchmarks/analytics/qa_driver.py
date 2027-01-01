"""Query-wide admission and bounded scatter/gather. No SQL parsing here."""

from __future__ import annotations

import json
import secrets
import socket
import tempfile
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass
from hashlib import sha256
from threading import Event, Lock
from time import monotonic, monotonic_ns

import qa_batches
from qa_index import Catalog, Selector, spans, tasks
from qa_native import Stream, batch_width, bind, remaining, verify
from qa_wire import routing, text_keys
from qa_worker import GRANT_CAP, PARTIAL_CAP, RPC, TASK_CAP, execute, packed, unpacked
from r2_pages import MIB, check, digest, encode, integer


@dataclass(frozen=True)
class Budget:
    workers: int = 4
    memory_mib: int = 1280
    scratch_mib: int = 160
    descriptors: int = 160
    groups: int = 4096
    index_mib: int = 64
    index_gets: int = 16384
    data_mib: int = 4096
    data_gets: int = 32768
    exchange_mib: int = 512
    # An explicit per-task ceiling remains a hard policy. By default
    # bounded batches replace the historical four MiB response buffer.
    partial_mib: int | None = None
    output_mib: int | None = None
    seconds: int = 180

    def reserve(self, available, *, local=False):
        workers = integer(self.workers, 1, 4)
        memory = integer(self.memory_mib, 1, 1 << 20)
        files = integer(self.descriptors, 1, 1 << 20)
        disk = integer(self.scratch_mib, 0, 1 << 20)
        integer(self.groups, 2, 32768)
        check(self.groups & (self.groups - 1) == 0, "groups must be a power of two")
        if self.partial_mib is not None:
            integer(self.partial_mib, 1, 1 << 40)
        if self.output_mib is not None:
            integer(self.output_mib, 1, 1 << 20)
        integer(self.seconds, 1, 3600)
        for n in (
            self.index_gets,
            self.data_gets,
            self.index_mib,
            self.data_mib,
            self.exchange_mib,
        ):
            integer(n, 1, 1 << 40)
        # Each process receives one 256 MiB deployment slot. The reserved
        # coordinator also owns the live selector, directory and reply queue.
        lanes = min(available, workers, memory // 256 - 1, files // 32 - 1)
        check(lanes > 0, "reserve one reader and a coordinator")
        # Local workers share the same operator-controlled filesystem.
        # Dedicated endpoints additionally enforce their own disk ceiling.
        share = disk // (lanes + 1)
        if not local:
            share = min(48, share)
        return {
            "lanes": lanes,
            "worker_scratch": share * MIB,
            "merge_scratch": (disk - lanes * share) * MIB,
            "descriptor_reserve": 32 * (lanes + 1),
            "memory_reserve_mib": 256 * (lanes + 1),
        }

    def output_limit(self, grant, result):
        if result is not None:
            return result.reserve(grant, self)
        # The legacy bytes API and historical comparison runners have no
        # streaming consumer. Callers opt in by supplying a FinalOutput.
        return integer(self.output_mib or 8, 1, 8) * MIB


class Cancellation:
    """Abort outstanding sockets when one query stage fails. No remote writes."""

    def __init__(self):
        self.event = Event()
        self.is_set = self.event.is_set
        self.connections = set()
        self.lock = Lock()

    def attach(self, sock):
        with self.lock:
            check(not self.is_set(), "query cancelled during request")
            self.connections.add(sock)
            return sock

    def detach(self, sock):
        with self.lock:
            self.connections.remove(sock)

    def set(self):
        with self.lock:
            self.event.set()
            for sock in self.connections:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass  # The peer or the HTTP client closed first.


def fits_request(size, grants):
    """Bound the largest signed request before the first grant is minted."""
    from ranged import MAX_GRANT
    from remote_worker import MAX_REQUEST

    # A conservative zlib compressBound, then padded base64. Grant
    # characters never need JSON escaping. 512 bytes covers all fixed
    # fields, delimiters, run, nonce, deadline, sequence and wire limit.
    encoded = 4 * ((size + (size >> 7) + 64 + 2) // 3)
    return grants <= GRANT_CAP and 512 + encoded + grants * (MAX_GRANT + 3) <= MAX_REQUEST


def admitted(assignments, ids, fixed, *, remote, partial_limit, extended, stride):
    """Bisect contiguous groups without splitting a row or issuing a retry."""
    def split(task, *, compact=False):
        groups = task[4]
        reads = spans(task, ids, fixed["definition"][1])
        rows = sum(task[3][i] for i, _ in groups)
        output = partial_limit if extended else min(
            partial_limit, rows * stride if fixed["control"] is None else PARTIAL_CAP)
        job = dict(fixed, task=task, output=output)
        payload = encode(job)
        if len(payload) <= TASK_CAP and (not remote or fits_request(len(payload), len(reads))):
            yield job, payload, reads
            return
        if len(groups) > 1:
            mid = len(groups) // 2
            yield from split([*task[:4], groups[:mid]])
            yield from split([*task[:4], groups[mid:]])
            return
        # A single wide group can still have a long list of page headers.
        # Reconstruct it from the same authenticated ranges in the worker.
        check(not compact, "one group exceeds the task description or grant cap")
        [(j, columns)] = groups
        small = [[*part[:5], None, *part[6:]] for part in columns]
        yield from split([*task[:4], [[j, small]]], compact=True)

    for assignment in assignments:
        yield from split(assignment)


def rpc(channel, store, job, payload, reads, deadline, nonce, number, cancel,
        plan, reserve, handoff):
    from remote_worker import MAX_REQUEST, MAX_RESPONSE

    check(not cancel.is_set(), "query cancelled")
    # Even a tiny answer would reserve the maximum ZQW1 envelope. When
    # the remaining exchange budget is smaller, ZQW2 enforces a sender
    # grant against the actual request and every framed response byte.
    streamed = job["output"] > PARTIAL_CAP or reserve < MAX_REQUEST + MAX_RESPONSE
    event = {
        "rpc": qa_batches.RPC if streamed else RPC,
        "payload": packed(payload),
        "nonce": nonce,
        "number": number,
        "run": store.run,
        "grants": [store.sign(obj, a, b, "data") for obj, a, b in reads],
        "timeout_ms": max(1, min(299000, int(remaining(deadline) * 1000))),
    }
    if streamed:
        # The grant includes the actual request. The additional JSON field
        # costs at most 32 bytes, including its 19-digit positive integer.
        event["wire"] = min(1 << 60, reserve - len(encode(event)) - 32)
    request = encode(event)
    check(len(request) <= MAX_REQUEST, "analytical request limit")
    if streamed:
        check(qa_batches.RECEIPT + qa_batches.HEADER.size <= event["wire"] <= reserve - len(request),
              "analytical exchange budget for request and receipt")
    expected = digest(request)
    before = monotonic_ns()
    if streamed:
        def accept(response):
            return qa_batches.receive(
                response, handoff, job["output"], batch_width(plan),
                int.from_bytes(plan[96:104], "little"), event["wire"], deadline,
            )

        reply, used = channel.analytical(request, deadline, cancel, receive=accept)
        data = b""
    else:
        raw = channel.analytical(request, deadline, cancel)
        used = len(raw)
        check(0 < used <= MAX_RESPONSE, "analytical response limit")
        reply = json.loads(raw)
    elapsed = monotonic_ns() - before
    check(
        isinstance(reply, dict)
        and reply.get("rpc") == event["rpc"]
        and reply.get("key") == expected
        and reply["image"] == job["image"],
        "invalid or refused analytical task",
    )
    if not streamed:
        data = unpacked(reply["body"], job["output"])
        check(digest(data) == reply["sha"], "analytical reply checksum")
    check(
        integer(reply["gets"]) == len(reads)
        and integer(reply["rx"]) == sum(b - a for _, a, b in reads),
        "analytical receipt mismatch",
    )
    stats = Counter(
        request_bytes=len(request),
        reply_bytes=used,
        rpc_ns=elapsed,
        opens=integer(reply["opens"], 0, len(reads)),
        worker_ns=integer(reply["worker_ns"]),
        read_ns=integer(reply["read_ns"]),
        worker_spill=integer(reply["spill"], 0, job["scratch"]),
        worker_label_spill=integer(reply["label_spill"], 0, reply["spill"]),
        control_stage=integer(reply["stage"], 0, 16 * MIB),
    )
    return data, stats


def local_job(store, root, work, job, deadline, cancel, handoff):
    start = monotonic_ns()

    def fetch(obj, a, b, _):
        check(not cancel.is_set(), "query cancelled")
        return store.span(obj, a, b, "data")

    data, spill, labels, _, _ = execute(
        root, job, fetch, work, deadline, cancelled=cancel.is_set, emit=handoff,
        scratch_limit=job["scratch"],
    )
    return data, Counter(worker_ns=monotonic_ns() - start, worker_spill=spill,
                         worker_label_spill=labels)


def run(
    root,
    store,
    pin,
    sql,
    budget=Budget(),
    *,
    folder=None,
    channels=None,
    no_index=False,
    control=None,
    result=None,
):
    """Return CSV bytes only after every worker and the merger succeed."""
    start = monotonic_ns()
    local = channels is None
    check(result is None or control is None, "final staging requires native execution")
    grant = budget.reserve(budget.workers if local else len(channels), local=local)
    output_limit = budget.output_limit(grant, result)
    if local:
        check(store.mode == "disk" and control is None, "local reader needs an immutable directory")
    else:
        check(pin["run"] == store.run and pin["mode"] == store.mode, "wrong remote origin")
        check(control is None or store.mode == "emulator", "comparison is local lab only")
    deadline = monotonic() + budget.seconds
    image = verify(root)
    if not local:
        store.read_deadline = deadline
    directory = Catalog(store, pin, byte_limit=budget.index_mib * MIB, get_limit=budget.index_gets)
    directory.project(root, sql, deadline)
    plan = bind(root, directory.header, sql, deadline)
    ids, keys = routing(plan)
    stamp = digest(plan)
    nonce = secrets.token_hex(16)
    stats = Counter(
        {
            k: 0
            for k in (
                "groups",
                "files",
                "rows",
                "tasks",
                "hit_groups",
                "forced_groups",
                "data_bytes",
                "data_gets",
                "request_bytes",
                "reply_bytes",
                "partial_bytes",
                "worker_spill",
                "worker_label_spill",
                "control_stage",
                "merge_spill",
                "peak_inflight",
                "worker_ns",
                "read_ns",
                "opens",
                "rpc_ns",
            )
        }
    )
    check(type(no_index) is bool, "scan option")
    register = sha256()
    lanes = grant["lanes"]
    cancel = Cancellation()
    free = list(reversed(range(lanes)))
    pending = {}
    partial_limit = budget.partial_mib * MIB if budget.partial_mib is not None else 1 << 60
    stride = int.from_bytes(plan[96:104], "little")
    # The binder marks text keys in the fourth word pair of each descriptor.
    # They can have extension records, even for one distinct value.
    extended = control is None and text_keys(plan)
    frame_width = batch_width(plan)
    send_lock = Lock()
    transferred = Counter(partial_frames=0, peak_frame=0)
    pause = monotonic_ns()
    if control is None:
        merger = Stream(
            root,
            plan,
            2,
            capacity=budget.groups,
            scratch=grant["merge_scratch"],
            output=output_limit,
            result=result,
            folder=folder,
            deadline=deadline,
        )
    else:
        from qa_control import merge

        merger = merge(
            root, folder, control, sql, grant["merge_scratch"], output_limit, deadline
        )
    bind_ns = pause - start

    with (
        tempfile.TemporaryDirectory(dir=folder) as work,
        Selector(root, deadline) as selector,
        merger as sink,
        ThreadPoolExecutor(lanes) as pool,
    ):

        def forward(block):
            check(not cancel.is_set(), "analytical merge cancelled")
            sink.partial(block)
            transferred.update(partial_bytes=len(block), partial_frames=1)
            transferred["peak_frame"] = max(transferred["peak_frame"], len(block))

        def deliver(fn, *args):
            # A text label may cross batches. Acquire only on first output so
            # all lanes can scan concurrently. The task boundary tells the
            # native merger to reject any unmatched extension. No key parsing.
            acquired = False

            def handoff(block):
                nonlocal acquired
                if not extended:
                    with send_lock:
                        forward(block)
                    return
                if not acquired:
                    send_lock.acquire()
                    acquired = True
                forward(block)

            try:
                data, measured = fn(*args, handoff=handoff)
                if data:
                    check(len(data) <= partial_limit, "exchange cap")
                    width = frame_width if control is None else len(data)
                    for offset in range(0, len(data), width):
                        handoff(data[offset:offset + width])
                if acquired:
                    sink.partial((60).to_bytes(8, "little") + bytes(stride - 8))
                return measured
            finally:
                if acquired:
                    send_lock.release()

        def drain():
            completed, _ = wait(pending, timeout=remaining(deadline), return_when=FIRST_COMPLETED)
            check(completed, "reader deadline")
            for job in completed:
                slot, reserved = pending.pop(job)
                measured = job.result()
                check(
                    measured["request_bytes"] + measured["reply_bytes"] <= reserved,
                    "exchange cap",
                )
                stats.update(measured)
                free.append(slot)

        try:
            fixed = dict(image=image, definition=directory.definition, field=directory.field,
                         plan=stamp, capacity=budget.groups, scratch=grant["worker_scratch"],
                         sql=sql, control=control)
            assignments = tasks(directory, selector, plan, stats, no_index=no_index)
            for job, payload, reads in admitted(assignments, ids, fixed, remote=not local,
                                                partial_limit=partial_limit, extended=extended, stride=stride):
                remaining(deadline)
                if not free:
                    drain()
                amount = sum(b - a for _, a, b in reads)
                check(
                    stats["data_bytes"] + amount <= budget.data_mib * MIB
                    and stats["data_gets"] + len(reads) <= budget.data_gets,
                    "analytical GET budget",
                )
                # Fixed-width operators emit at most one record per input row.
                output = job["output"]
                reserve = 0
                if not local:
                    from remote_worker import MAX_REQUEST, MAX_RESPONSE

                    def available():
                        return (budget.exchange_mib * MIB - stats["request_bytes"]
                                - stats["reply_bytes"] - sum(r for _, r in pending.values()))

                    reserve = MAX_REQUEST + (
                        qa_batches.reservation(output, frame_width)
                        if output > PARTIAL_CAP else MAX_RESPONSE
                    )
                    if output > PARTIAL_CAP:
                        # Compression reduces the wire cost only. Do not
                        # truncate a task's decoded rows to its wire share.
                        share = max(MAX_REQUEST + MAX_RESPONSE, budget.exchange_mib * MIB // lanes)
                        reserve = min(reserve, share)
                    while pending and available() < reserve:
                        drain()
                    if reserve > available() and control is None:
                        # Only the native worker can stream. Charge the
                        # request using its actual size inside rpc(), before
                        # opening a connection. No request is retried here.
                        reserve = available()
                    check(0 < reserve <= available(), "exchange budget")
                register.update(encode(job["task"]))
                number = stats["tasks"]
                stats.update(tasks=1, data_bytes=amount, data_gets=len(reads))
                slot = free.pop()
                if local:
                    job_handle = pool.submit(deliver, local_job, store, root, work, job, deadline, cancel)
                else:
                    job_handle = pool.submit(
                        deliver,
                        rpc,
                        channels[slot],
                        store,
                        job,
                        payload,
                        reads,
                        deadline,
                        nonce,
                        number,
                        cancel,
                        plan,
                        reserve,
                    )
                pending[job_handle] = slot, reserve
                stats["peak_inflight"] = max(stats["peak_inflight"], len(pending))
            while pending:
                drain()
            data = sink.finish()
            stats.update(transferred)
            stats["merge_spill"] = sink.spill
            stats["merge_label_spill"] = sink.label_spill
            stats["rank_spill"] = sink.rank_spill
        finally:
            cancel.set()
            for job_handle in pending:
                job_handle.cancel()
    remaining(deadline)
    receipt = dict(
        stats,
        elapsed_ns=monotonic_ns() - start,
        bind_ns=bind_ns,
        plan=stamp,
        assignment=register.hexdigest(),
        group_slots=sink.capacity,
        image=image,
        index_gets=directory.gets,
        index_bytes=directory.size,
        index_cache=directory.peak,
        columns=[directory.mapping[i - 1] for i in ids],
        key_count=len(keys),
        pruned=bool(keys and not no_index and not directory.scan_all),
        index_fallback=directory.meta.get("scan_all"),
        output_bytes=len(data),
        answer=digest(data),
        reservation=grant,
        source_rows=directory.meta["rows"],
        source_bytes=directory.meta["size"],
        source_groups=directory.meta.get("storage", {}).get("source_groups", directory.meta["groups"]),
        read_layout=directory.meta.get("storage", {}),
    )
    if result is not None:
        receipt.update(result.seal(sink.spill))
    return data, receipt
