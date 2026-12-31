"""Dedicated fixed-pool exchange. The coordinator transports receipts and ordered streams.

There are no bucket writes or durable checkpoints. Retries select new
task attempts or a different reducer process. Missing input fails closed.
"""

import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from secrets import token_hex
from tempfile import TemporaryFile
from time import monotonic
from time import monotonic_ns as clock

from cases import Case
from endpoints import request, verify
from exchange_node import CLEAR, JOIN, MAP, OWNER, PROCESS, post, traffic
from membership import Membership
from native import LostWorker
from peer_spill import PacedFile, paced, merge_limit, padding, receive, run_limit
from r2_pages import MIB, check, chunks, digest, encode, integer
from ranged import time_left
from round_driver import Stages, job_timeout, milliseconds, window_size
from route_wire import (
    MAX_META,
    MAX_TX,
    ROUTE_SHA,
    control_body,
    unpack_control,
    merge,
    open_piece,
    validate_piece,
)


def bound_case(key, sql):
    # Zero's planner has already bound SQL and the feature key. Allow
    # exactly the canonical order shared by the two native executables.
    base = Case(key, True)
    if sql == base.sql:
        return base
    tail = sql.removeprefix(base.sql + " LIMIT ")
    check(
        tail.isascii() and tail.isdecimal() and len(tail) <= 10,
        "expected ordered group count",
    )
    case = Case(key, True, integer(int(tail), 1, 1 << 31))
    check(case.sql == sql, "noncanonical grouped order")
    return case


def map_parts(answer, scope, t, attempt, slot, fan, binary, side=None):
    r = answer["receipt"]
    body = answer["body"]
    parts = body["parts"]
    check(body["scope"] == scope and len(parts) == fan, "partition count or generation")
    for i, p in enumerate(parts):
        validate_piece(p, i, t.number, side)
        check(
            (p["task"], p["attempt"], p["source"], p["input"])
            == (t.key, attempt, slot, r["sha"]),
            "misbound partition",
        )
        if binary:
            check(
                p["size"] >= 48 and (p["size"] - 48) % 16 == 0, "binary partition size"
            )
    check(
        sum(p["size"] for p in parts) == r["size"] + (fan - 1) * 48 * binary,
        "partial accounting",
    )
    check(integer(body["usage"]["rc"]) == 0, "partition failed")
    return parts


def check_owner(meta, q, scope, wire):
    check(
        meta["scope"] == scope and meta["request"] == digest(encode(q)),
        "stale owner receipt",
    )
    for field in ("owner", "attempt", "slot", "tasks"):
        check(integer(meta[field]) == q[field], "wrong owner reply")
    check(
        integer(meta["usage"]["rc"]) == 0
        and integer(meta["stats"]["consumed"]) == q["tasks"],
        "owner coverage",
    )
    check(meta["transfers"] == traffic(scope, q["parts"], q["slot"]), "peer accounting")
    cap = integer(q["plan"]["case"][2])
    check(not cap or integer(meta["rows"]) <= cap, "owner row limit")
    # Disk replies have already been decoded, counted and hashed by
    # receive() into a private attempt file. Only then accept its identity.
    if "disk" in q["plan"]:
        check(wire is None, "expected a file reply")
        raw = None
        length = integer(meta["part"]["size"], 0, q["result_limit"])
    else:
        raw = open_piece(meta["part"], wire, q["plan"]["codec"], q["result_limit"])
        check(raw.count(b"\n") == integer(meta["rows"]), "incomplete owner rows")
        length = len(raw)
    if "relation" in q["plan"]:
        from relation_ops import Shape

        shape = Shape.decode(q["plan"])
        integer(meta["stats"]["spool"], 0, run_limit(q["plan"]))
        if shape.scalar:
            check(meta["rows"] == 1 and 2 <= length <= 21, "one scalar per owner")
    return raw


class Exchange(Stages):
    def __init__(self, fan, fault=None, *, ledger=None):
        check(integer(fan) in (1, 2, 4), "unknown owner count")
        self.fan = fan
        self.fault = fault
        self.stats = Counter()
        self.stage_bytes = 0
        self.side = None
        self.counts = []
        self.start_rounds()
        self.compact = True
        self.members = None
        self.rescue = None
        self.ledger = ledger
        if ledger:
            ledger.driver = self

    def send(self, slot, path, q, cap, *, sink=None):
        e = self.fleet.channels[slot]
        original = encode(q)
        payload = original
        headers = e.headers
        if self.members:
            headers = {**headers, PROCESS: self.members.joined[slot]}
        compact = "plan" in q and self.codec == "zlib1" and self.compact
        if compact:
            headers = {**headers, "Accept-Encoding": "deflate"}
            payload = control_body(original)
            if len(payload) < len(original):
                headers["Content-Encoding"] = "deflate"
        with self.fleet.lock:
            self.stats["control_saved"] += len(original) - len(payload)
            self.fleet.transfer.update(calls=1, request_bytes=len(payload))
            key = path.rsplit("/", 1)[-1]
            self.stats[key + "_requests"] += len(payload)
            self.fleet.busy += 1
            self.fleet.transfer["peak_calls"] = max(
                self.fleet.transfer["peak_calls"], self.fleet.busy
            )
        try:
            with post(
                e.netloc, e.tls["context"], headers, path, payload, self.end, cap
            ) as (res, n):
                if sink is not None:
                    check(
                        path == OWNER and not res.headers.get_all("Content-Encoding"),
                        "invalid spool encoding",
                    )
                    meta = receive(
                        res,
                        n,
                        q["result_limit"],
                        self.codec,
                        sink,
                        lambda: time_left(self.end),
                    )
                    with self.fleet.lock:
                        self.fleet.transfer.update(response_bytes=n)
                        self.stats[key + "_responses"] += n
                    return meta, n
                raw = res.read(n)
                with self.fleet.lock:
                    self.fleet.transfer.update(response_bytes=len(raw))
                    self.stats[key + "_responses"] += len(raw)
                check(len(raw) == n, "short reply")
                encoding = res.headers.get_all("Content-Encoding")
                if encoding:
                    check(compact and path != OWNER, "unexpected compressed reply")
                    raw = unpack_control(raw, encoding, MAX_META)
                    check(len(raw) > n, "expanding control frame")
                    with self.fleet.lock:
                        self.stats["control_saved"] += len(raw) - n
                return raw
        except LostWorker:
            with self.fleet.lock:
                self.fleet.transfer.update(lost=1)
                self.stats.update(uncertain_calls=1)
            raise
        finally:
            with self.fleet.lock:
                self.fleet.busy -= 1

    def charge(self, n):
        if self.ledger:
            self.ledger.charge(exchange=n)
        self.stage_bytes += n
        check(self.stage_bytes <= self.plan["budget"], "exchange transfer budget")

    def map(self, item):
        t, attempt, slot = item
        ms = milliseconds(self.end)
        raw, image, limit = request(
            self.store, t, attempt, self.spec["case"], self.codec, ms
        )
        q = dict(plan=self.plan, map=json.loads(raw), slot=slot, ms=ms)
        if self.side is not None:
            q["side"] = self.side
        if self.folds:
            q["round"] = self.folds
        start = clock()
        reply = self.send(slot, MAP, q, MAX_META)
        a = verify(reply, t, attempt, image, limit, self.codec, partitions=True)
        if self.members:
            check(a["instance"] == self.members.joined[slot], "wrong map process")
        opens = integer(a["body"]["range_opens"], int(t.gets > 0), t.gets)
        check(self.plan.get("batch_ranges", False) or opens == t.gets, "range sockets")
        self.store.account("data", t.gets, t.size, a["read_ns"])
        with self.fleet.lock:
            self.fleet.transfer.update(
                accepted_reads=t.gets,
                worker_ns=a["worker_ns"],
                span_ns=a["read_ns"],
                call_ns=clock() - start,
            )
            self.fleet.instances.add(a["instance"])
            self.stats.update(route_ns=a["body"]["route_ns"], range_opens=opens)
        pieces = map_parts(
            a, self.scope, t, attempt, slot, self.fan, self.binary, self.side
        )
        lost = (self.fault == "map" and self.side in (None, 0)) or (
            self.fault == "right-map" and self.side == 1
        )
        if lost and attempt == t.number == 1:
            raise LostWorker("lost complete map reply")
        return a["receipt"], pieces, clock() - start

    def join(self, slot):
        q = dict(scope=self.scope, slot=slot, round=self.folds)
        response = self.send(slot, JOIN, q, MAX_META)
        check(
            response == encode(dict(joined=digest(encode(q)), instance=self.members.joined[slot])),
            "wrong admission receipt",
        )

    def waves(self, tasks, bound, workers, window, space):
        members = self.members
        if members and not members.revision:
            members.observe("opening", self)
            members.admit(self, workers)
        for batch in chunks(tasks, min(4, bound)):
            space()
            if not members:
                self.before_batch(len(batch), bound, workers, window)
                yield dict(enumerate(batch))
                continue
            # Keep at most four descriptors queued. Pull work lazily from
            # the pinned index, never build a table-sized scheduling list.
            remaining = list(batch)
            since = clock()
            while remaining:
                if members.rate:
                    members.pace(self.end)
                members.observe("queued", self, len(remaining), since)
                members.release(self, workers)
                members.admit(self, workers)
                if self.rescue:
                    self.rescue.restore(self, window)
                if (members.held & members.draining.keys()) - members.owners:
                    self.fold(workers, window)
                    continue
                before = self.folds
                self.before_batch(min(len(remaining), len(members.ready)), bound, workers, window)
                if self.folds != before:
                    continue
                wave = dict(zip(members.ready, remaining))
                if self.rescue and not self.rescue.fits(wave):
                    check(self.live > 0, "wave exceeds replay memory")
                    self.fold(workers, window)
                    continue
                members.dispatching(since)
                del remaining[: len(wave)]
                yield wave

    def maps(self, tasks, window, workers, space):
        control = getattr(getattr(self, "fleet", None), "membership", None)
        if control and not self.members:
            self.members = Membership(control, self.fan, self.scope, self.stats)
        members = self.members
        bound = window_size(self.spec)
        self.compact = self.spec.get("compact_control", True)
        check(type(self.compact) is bool, "control encoding mode")
        bodies = sha256()
        calls = waves = slow = 0
        for batch in self.waves(tasks, bound, workers, window, space):
            pending = batch
            for t in batch.values():
                window.issue(t)
            received = {}
            while pending:
                start = clock()
                slots = [(i, t, window.lease(t.number)[2]) for i, t in pending.items()]
                if self.ledger:
                    for _, t, a in slots:
                        self.ledger.attempt(a)
                        self.ledger.charge(data_gets=t.gets, data_bytes=t.size)
                if members:
                    if members.rate:
                        members.pace(self.end)
                        members.reserve(sum(t.size for i, t, a in slots))
                    tickets = {i: members.lease(i, t.number, a) for i, t, a in slots}
                sends = [
                    (i, t, a, workers.submit(self.map, (t, a, i))) for i, t, a in slots
                ]
                if members:
                    members.observe("reading", self)
                calls += len(sends)
                pending = {}
                for i, t, a, future in sends:
                    try:
                        r, pieces, ns = future.result()
                    except LostWorker:
                        if members:
                            del members.inflight[i]
                        pending[i] = t
                        continue
                    if members:
                        members.finish(tickets[i], members.joined[i], t.size, ns)
                    slow = max(slow, ns)
                    check(window.deliver(t.number, a, encode(r)), "stale map receipt")
                    if self.ledger:
                        self.ledger.charge(partial=r["size"])
                    received[i] = pieces
                waves += clock() - start
            for i, t in batch.items():
                r = window.slots[t.number].receipt
                bodies.update(r["size"].to_bytes(8, "little") + bytes.fromhex(r["sha"]))
                if self.rescue:
                    self.rescue.remember(self, i, t, r)
                self.remember(received[i])
                window.accept(t.number)
        if self.rescue:
            members.observe("sealing", self)
            self.rescue.restore(self, window)
            calls += self.stats["recreated_tasks"]
        return self.outputs, dict(
            launched=calls,
            longest_ns=slow,
            waves_ns=waves,
            restored=0,
            partial_sha=bodies.hexdigest(),
            pipe_body_bytes=0,
            feed_ns=0,
        )

    def reduce(self, q, path=None):
        slot = q["slot"]
        cap = q["result_limit"] + MAX_META + padding(q["plan"]) + 1
        try:
            if path is None:
                reply = self.send(slot, OWNER, q, cap)
                header, lf, wire = reply.partition(b"\n")
                check(lf and len(header) <= MAX_META, "missing owner receipt")
                meta = json.loads(header)
                check(encode(meta) == header, "noncanonical owner receipt")
                n = len(reply)
            else:
                with PacedFile(path.open("xb")) as sink:
                    meta, n = self.send(slot, OWNER, q, cap, sink=sink)
                wire = None
            data = check_owner(meta, q, self.scope, wire)
            with self.fleet.lock:
                self.stats.update(meta["transfers"])
                self.stats.update(
                    owner_wire=meta["part"]["wire"],
                    owner_reply_bytes=n,
                    owner_attempts=1,
                )
            if self.fault == "owner" and q["attempt"] == 1 and q["owner"] == 0:
                raise LostWorker("lost complete owner reply")
            return meta, data
        except LostWorker:
            if path is not None:
                path.unlink(missing_ok=True)
            raise

    def owners(self, workers, outputs, window, folder, work, result):
        if self.fault == "forget-map":
            self.release(0)
        disk = "disk" in self.plan
        final_limit = merge_limit(self.plan)
        owner_limit = run_limit(self.plan)
        extra = padding(self.plan)
        pending = list(range(self.fan))
        accepted = {}
        received = 0
        attempt = 0
        start = clock()
        while pending:
            attempt += 1
            check(attempt <= window.pool.attempts, "owner attempts exhausted")
            if self.ledger:
                self.ledger.attempt(attempt)
            requests = []
            for i in pending:
                slot = i if disk or self.members else (i + attempt - 1) % 4
                parts = outputs[i]
                q = dict(
                    plan=self.plan,
                    slot=slot,
                    owner=i,
                    attempt=attempt,
                    parts=parts,
                    tasks=window.accepted,
                    ms=milliseconds(self.end),
                )
                if self.counts:
                    q["counts"] = self.counts
                if self.members:
                    q["sources"] = self.members.source_ids()
                self.final_barrier(q)
                t = traffic(self.scope, parts, slot)
                self.charge(t["peer_bytes"] + t["peer_requests"])
                self.stats.update(peer_reserved=t["peer_bytes"] + t["peer_requests"])
                requests.append(q)
            # Bound compressed and decoded owner replies *before* issuing
            # the wave. A lost reply has already used its entire allowance.
            left = self.plan["budget"] - self.stage_bytes
            cap = min(
                owner_limit,
                (final_limit - received) // len(requests),
                left // len(requests) - extra,
            )
            if disk:
                from relation_ops import Shape

                if Shape.decode(self.plan).scalar:
                    cap = min(cap, 21)
            if self.plan["case"][2]:
                cap = min(cap, 33 * self.plan["case"][2])
            for q in requests:
                q["result_limit"] = integer(cap, 1, owner_limit)
                self.charge(cap + extra)
            calls = [
                (
                    q["owner"],
                    workers.submit(self.reduce, q, work / f"owner-{q['owner']}")
                    if disk
                    else workers.submit(self.reduce, q),
                )
                for q in requests
            ]
            if self.members:
                self.members.observe("merging", self)
            pending = []
            for i, future in calls:
                try:
                    meta, data = future.result()
                except LostWorker:
                    pending.append(i)
                    continue
                check(i not in accepted, "duplicate completion")
                accepted[i] = meta
                received += meta["part"]["size"]
                check(received <= final_limit, "rank byte budget")
                if data is not None:
                    with (work / f"owner-{i}").open("xb") as out:
                        check(out.write(data) == len(data), "short owner spool")
                del data
            del calls, future
        reduce_ns = clock() - start
        ranked = [accepted[i] for i in range(self.fan)]
        sizes = [m["part"]["size"] for m in ranked]
        start = clock()
        with paced(TemporaryFile(dir=work), disk) as src:
            src.write(bytes(64))
            for i, meta in enumerate(ranked):
                path = work / f"owner-{i}"
                checksum = sha256()
                with path.open("rb") as f:
                    while block := f.read(65536):
                        time_left(self.end)
                        checksum.update(block)
                        check(src.write(block) == len(block), "short final spool")
                check(
                    checksum.hexdigest() == meta["part"]["sha"], "corrupt owner spool"
                )
                path.unlink()
            limit = self.plan["case"][2]
            n = sum(m["rows"] for m in ranked)
            expected = min(limit, n) if limit else n
            if "relation" in self.plan:
                from relation_ops import Shape, finish

                shape = Shape.decode(self.plan)
                usage = finish(
                    folder,
                    src,
                    sizes,
                    shape,
                    result,
                    disk_limit=final_limit if disk else None,
                    guard=lambda: time_left(self.end),
                )
                if shape.expanded:
                    # An ordered key can stand for many identical rows.
                    check(
                        (not n and not result.rows)
                        or n > 0
                        and expected <= result.rows
                        and (not limit or result.rows <= limit),
                        "expanded row count",
                    )
                else:
                    check(
                        result.rows == (1 if shape.scalar else expected),
                        "relational row count",
                    )
            else:
                usage = merge(folder, src, sizes, limit, result)
                check(result.rows == expected, "ranked row count")
        self.stats.update(
            reduce_ns=reduce_ns,
            rank_ns=clock() - start,
            owner_rounds=attempt,
            candidates=n,
            rank_bytes=sum(sizes),
        )
        scratch = [m["stats"] for m in ranked]
        stats = {"consumed": window.accepted}
        if self.binary:
            stats.update(
                {
                    k: sum(d[k] for d in scratch)
                    for k in ("runs", "read", "written", "groups")
                }
            )
            stats.update(
                {
                    k: max(d[k] for d in scratch)
                    for k in ("peak_scratch", "peak_keys", "passes")
                }
            )
        return ranked, stats, usage

    def cleanup(self, workers):
        # An exception from one future can leave the others pulling
        # partitions. Join all callers before releasing the old session.
        import sys

        def clear(executor):
            if self.members:
                self.members.release(self, executor, final=True)
            elif not getattr(self.fleet, "membership", None):
                list(executor.map(self.release, range(4)))

        if sys.exception() is not None:
            workers.shutdown(wait=True)
            self.end = monotonic() + 5
            with ThreadPoolExecutor(4) as recovery:
                clear(recovery)
        else:
            self.end = monotonic() + 5
            clear(workers)

    def release(self, slot):
        body = self.send(slot, CLEAR, dict(scope=self.scope), MAX_META)
        check(body == encode(dict(released=self.scope)), "wrong generation released")

    def run(
        self,
        store,
        fleet,
        spec,
        engine,
        tasks,
        window,
        key,
        result,
        work,
        timeout,
        space,
    ):
        check(
            all(getattr(e, "tls", {}).get("context") for e in fleet.channels),
            "exchange requires TLS endpoints",
        )
        check(
            len({e.netloc for e in fleet.channels}) == 4,
            "four dedicated slots required",
        )
        self.store, self.fleet, self.spec = store, fleet, spec
        self.end = min(
            monotonic() + job_timeout(spec, timeout),
            getattr(store, "read_deadline", float("inf")),
        )
        self.binary = engine.name == "zero"
        self.codec = spec.get("codec", "raw")
        case = bound_case(key, spec["sql"])
        self.plan = dict(
            job=digest(encode(spec)),
            batch_ranges=spec.get("batch_ranges", True),
            session=token_hex(32),
            route=ROUTE_SHA,
            fan=self.fan,
            budget=min(MAX_TX, window.pool.exchange_mib * MIB),
            engine=engine.name,
            image=engine.image,
            groups=window.opts.groups,
            scratch=window.opts.scratch_mib,
            case=[case.key, case.group, case.limit],
            codec=self.codec,
        )
        self.scope = digest(encode(self.plan))
        with ThreadPoolExecutor(4) as workers:
            try:
                outputs, details = self.maps(tasks, window, workers, space)
                start = clock()
                ranked, stats, usage = self.owners(
                    workers, outputs, window, engine.binaries, work, result
                )
                time_left(self.end)
            finally:
                self.cleanup(workers)
        details["finish_ns"] = clock() - start
        details["exchange"] = dict(
            fan=self.fan, owners=ranked, charged=self.stage_bytes, **self.stats
        )
        return details, stats, usage
