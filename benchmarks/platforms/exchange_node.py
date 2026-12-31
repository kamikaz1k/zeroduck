"""Read-only, direct exchange for a dedicated fixed pool. No bucket writes.

Only the deployment can install peer addresses. One serial compute lane
and a separate serial piece server per worker avoid cyclic pull deadlock.
"""

import json
import os
import re
import ssl
from contextlib import ExitStack, contextmanager
from copy import copy
from http.client import HTTPException, HTTPSConnection
from pathlib import Path
from secrets import compare_digest
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic, monotonic_ns

from cases import Case
from native import LostWorker, Zero
from peer_spill import LocalRun, Reply, location, release, run_limit, scratch_mib
from r2_pages import check, digest, encode, hexword, integer
from ranged import TaskRanges, time_left
from remote_worker import HERE, INSTANCE, control_binary, origin, run
from route_wire import (
    MAX_HELD,
    MAX_MESSAGE,
    MAX_META,
    MAX_OWNER,
    MAX_PIECES,
    MAX_RUNS,
    MAX_MAP,
    MAX_TX,
    ROUTE_SHA,
    address,
    control_body,
    unpack_control,
    open_piece,
    partition,
    seal,
)
from runtime import Result
from scatter_limits import MAX_ATTEMPTS

MAP = "/exchange/map"
OWNER = "/exchange/reduce"
FOLD = "/exchange/fold"
TRIM = "/exchange/advance"
CLEAR = "/exchange/release"
PULL = "/exchange/pieces"
JOIN = "/exchange/join"
PROCESS = "X-ZeroDuck-Instance"


class StateGone(ValueError):
    """The worker no longer retains a required generation."""


def check_plan(plan):
    hexword(plan["job"])
    hexword(plan["session"])
    check(
        plan["route"] == ROUTE_SHA and plan["codec"] in ("raw", "zlib1"),
        "exchange version",
    )
    check(integer(plan["fan"]) in (1, 2, 4), "invalid owner count")
    integer(plan["groups"], 1, 131072)
    integer(plan["scratch"], 0, 48)
    integer(plan["budget"], 1, MAX_TX)
    key, group, k = plan["case"]
    integer(key, -(1 << 31), (1 << 31) - 1)
    integer(k, 0, 1 << 31)
    check(
        group is True and plan["engine"] in ("duckdb", "zero"), "expected grouped count"
    )
    if "relation" in plan:
        from relation_ops import Shape

        Shape.decode(plan)
    if "disk" in plan:
        location(plan)
    return Case(key, group, k)


class Pieces:
    """At most one map generation retained per dedicated compute slot."""

    def __init__(self, slot):
        self.slot = slot
        self.lock = Lock()
        self.live = {}
        self.held = 0
        self.scope = None
        self.expires = 0
        self.last_admission = None
        self._drop()

    def join(self, scope, epoch):
        # A newly launched reader can enter a nonzero round. Only the
        # original reducer can serve a retained prefix.
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()
            if self.scope is None:
                check(self.last_admission != scope, "retired admission")
                self.scope = self.last_admission = scope
                self.round = epoch
            check(
                self.scope == self.last_admission == scope and self.round == epoch,
                "conflicting reader admission",
            )
            self.expires = monotonic() + 300

    def admitted(self, scope):
        with self.lock:
            if self.scope != scope or self.last_admission != scope or monotonic() >= self.expires:
                raise StateGone("reader admission expired")

    def clear(self, scope, *, fenced=False):
        with self.lock:
            if fenced:
                check(
                    self.last_admission == scope and self.scope in (None, scope),
                    "cannot release a different query",
                )
            if scope == self.scope:
                self._drop()

    def _drop(self):
        release(getattr(self, "prefixes", {}))
        release(getattr(self, "pending", {}))
        self.cap = MAX_OWNER + 131072
        self.live.clear()
        self.scope = None
        self.held = 0
        self.round = 0
        self.prefixes = {}
        self.pending = {}
        self.ack = None
        self.last_trim = None

    def expire(self):
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()

    def available(self, scope, epoch):
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()
            if epoch and self.scope is None:
                raise StateGone("lost committed prefix")
            check(
                self.scope in (None, scope) and self.round == epoch,
                "misdirected generation",
            )

    def save(self, scope, entries, epoch=0):
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()
            if epoch and self.scope is None:
                raise StateGone("worker state expired while mapping")
            check(self.scope in (None, scope), "worker already in use")
            check(epoch == self.round and self.ack is None, "stale map round")
            check(not self.live.keys() & entries.keys(), "repeated map attempt")
            n = self.held + sum(map(len, entries.values()))
            check(
                n <= MAX_HELD
                and len(self.live) + len(entries) <= MAX_PIECES * 4 * MAX_ATTEMPTS,
                "partition buffer full",
            )
            self.live.update(entries)
            self.held = n
            self.expires = monotonic() + 300
            self.scope = scope

    def retry(self, scope, epoch, request):
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()
            if epoch and self.scope is None:
                raise StateGone("lost fold state")
            check(self.scope in (None, scope) and epoch == self.round, "stale round")
            if self.ack is not None:
                check(self.ack["request"] == request, "conflicting fold")
                return self.ack
            return None

    def prepare(self, scope, epoch, entries, receipt, *, disk_limit=None):
        with self.lock:
            check(
                self.scope in (None, scope)
                and self.ack is None
                and self.round == epoch,
                "repeated fold",
            )
            cap = MAX_OWNER + 131072 if disk_limit is None else disk_limit
            check(
                len(entries) <= 2
                and all(
                    isinstance(v, LocalRun) == (disk_limit is not None)
                    for v in entries.values()
                )
                and sum(map(len, entries.values())) <= cap,
                "oversized prefix",
            )
            self.cap = cap
            self.pending = entries
            self.ack = receipt
            self.scope = scope
            self.expires = monotonic() + 300

    def trim(self, scope, epoch, ids):
        """After all owners accepted, discard this round's maps and old prefixes.

        An acknowledgement may be lost. Retrying an advance must never
        delete a later map or roll back a prefix.
        """
        with self.lock:
            if monotonic() >= self.expires:
                self._drop()
            check(self.scope in (None, scope), "wrong advance scope")
            if self.scope is None and (epoch or ids):
                raise StateGone("lost prepared prefix")
            check(
                type(ids) is list and len(ids) == len(set(ids)) <= MAX_RUNS,
                "invalid retained set",
            )
            token = digest(encode([scope, epoch, ids]))
            if self.last_trim == token:
                return token
            check(epoch == self.round, "nonconsecutive advance")
            if self.ack is None:
                check(not ids and not self.prefixes, "missing prepared fold")
            else:
                keep = [address(scope, p) for p in self.ack["prefixes"]]
                check(keep == ids, "incomplete retained set")
            available = self.prefixes | self.pending
            if not all(k in available for k in ids):
                raise StateGone("missing prepared prefix")
            check(
                sum(len(available[k]) for k in ids) <= self.cap,
                "held prefix bytes",
            )
            self.prefixes = {k: available[k] for k in ids}
            release(available, self.prefixes)
            self.live.clear()
            self.held = 0
            self.pending = {}
            self.ack = None
            self.round += 1
            self.scope = scope
            self.expires = monotonic() + 300
            self.last_trim = token
            return token

    def read(self, scope, ids, *, local=False):
        with self.lock:
            if self.scope is None or monotonic() >= self.expires:
                raise StateGone("unavailable generation")
            check(self.scope == scope, "wrong session")
            check(
                1 <= len(ids) <= MAX_PIECES and len(ids) == len(set(ids)),
                "repeated pull",
            )
            if any(i not in self.live and i not in self.prefixes for i in ids):
                raise StateGone("missing partition")
            out = [self.live[i] if i in self.live else self.prefixes[i] for i in ids]
            check(
                local or not any(isinstance(x, LocalRun) for x in out),
                "local disk only",
            )
            return out


def requests_by_source(scope, parts):
    grouped = {}
    for p in parts:
        grouped.setdefault(
            (p.get("side", 0), "through" not in p, p["source"]), []
        ).append(p)
    for (_, _, source), group in sorted(grouped.items()):
        ids = [address(scope, p) for p in group]
        yield source, group, dict(scope=scope, ids=ids)


def traffic(scope, parts, slot):
    peer_requests = peer_bytes = local_bytes = transfers = 0
    for source, group, q in requests_by_source(scope, parts):
        n = sum(p["wire"] for p in group)
        if source == slot:
            local_bytes += n
        else:
            peer_requests += len(encode(q))
            peer_bytes += n
            transfers += 1
    return dict(
        peer_requests=peer_requests,
        peer_bytes=peer_bytes,
        local_bytes=local_bytes,
        transfers=transfers,
    )


@contextmanager
def post(host, tls, headers, path, payload, end, max_size):
    check(0 < len(payload) <= MAX_MESSAGE, "exchange manifest too large")
    c = HTTPSConnection(host, timeout=time_left(end), context=tls)
    try:
        c.request("POST", path, body=payload, headers=headers)
        c.sock.settimeout(time_left(end))
        response = c.getresponse()
        if response.status == 410:
            raise StateGone("peer lost an intermediate partition")
        if response.status in (429, 500, 502, 503, 504):
            raise LostWorker("exchange server unavailable")
        if PROCESS in headers:
            check(response.headers.get_all(PROCESS) == [headers[PROCESS]], "wrong responder")
        check(
            response.status == 200 and response.getheader("Transfer-Encoding") is None,
            "exchange refused",
        )
        n = integer(int(response.getheader("Content-Length")), 0, max_size)
        yield response, n
        check(not response.read(1), "unexpected exchange bytes")
        time_left(end)
    except (OSError, HTTPException) as exc:
        raise LostWorker("broken exchange") from exc
    finally:
        c.close()


class ExchangeNode:
    def __init__(self, cfg):
        self.slot = integer(cfg["slot"], 0, 3)
        peers = cfg["peers"]
        check(
            len(peers) == len(set(peers)) == 4
            and all(re.fullmatch("[a-z0-9-]{1,63}", p) for p in peers),
            "invalid peers",
        )
        self.peers = [f"{p}:8081" for p in peers]
        self.headers = {
            "Content-Type": "application/json",
            "Connection": "close",
            "Authorization": "Bearer " + cfg["token"],
        }
        self.tls = ssl.create_default_context(cadata=cfg["cert"])
        self.controls = os.environ.get("ZD_CONTROLS") == "1"
        self.pieces = Pieces(self.slot)
        self.zero = Zero(HERE)

    def mapped(self, q, plan, scope, case, end):
        event = q["map"]
        binary = plan["engine"] == "zero"
        job = plan["job"]
        side = None
        if "relation" in plan:
            sides = plan["relation"]
            side = integer(q["side"], 0, len(sides["jobs"]) - 1)
            job = sides["jobs"][side]
            from relation_ops import Shape

            case = Shape.decode(plan).case(side)
        check(
            event["codec"] == plan["codec"]
            and event["control"] == (None if binary else case.control),
            "map engine",
        )

        def sink(path, r, guard, body):
            spec = json.loads(body)
            check(
                spec["query"] == job
                and spec["sql"] == case.sql
                and spec["groups"] == plan["groups"]
                and spec["scratch"] == plan["scratch"]
                and spec["image"] == plan["image"],
                "map job mismatch",
            )
            parts = []
            entries = {}
            start = monotonic_ns()
            for i, raw in partition(HERE, path, r, plan["fan"], binary, guard):
                part, wire = seal(raw, plan["codec"])
                part.update(
                    source=self.slot,
                    owner=i,
                    number=r["number"],
                    attempt=r["attempt"],
                    task=r["key"],
                    input=r["sha"],
                )
                if side is not None:
                    part["side"] = side
                parts.append(part)
                entries[address(scope, part)] = wire
            guard()
            self.pieces.save(scope, entries, integer(q.get("round", 0)))
            return dict(
                scope=scope,
                parts=parts,
                usage=r.pop("routing"),
                route_ns=monotonic_ns() - start,
            )

        with TaskRanges(origin(), plan.get("batch_ranges", False)) as task:
            reply = run(
                event, task, Path("/tmp"), end, controls=self.controls, sink=sink
            )
            reply["body"]["range_opens"] = task.opens
            return reply

    def fetch(self, scope, parts, end, codec, instances=None):
        for slot, group, req in requests_by_source(scope, parts):
            time_left(end)
            if slot == self.slot:
                for p, wire in zip(
                    group, self.pieces.read(scope, req["ids"], local=True), strict=True
                ):
                    if isinstance(wire, LocalRun):
                        check("through" in p, "expected a disk prefix")
                        yield wire.verify(p)
                        continue
                    yield open_piece(
                        p, wire, codec, MAX_OWNER if "through" in p else MAX_MAP
                    )
                continue
            total = sum(p["wire"] for p in group)
            headers = self.headers
            if instances is not None:
                headers = {**headers, PROCESS: hexword(instances[slot], 16)}
            with post(
                self.peers[slot],
                self.tls,
                headers,
                PULL,
                encode(req),
                end,
                MAX_HELD,
            ) as (res, n):
                check(total == n, "missing exchange bytes")
                for p in group:
                    time_left(end)
                    yield open_piece(
                        p,
                        res.read(p["wire"]),
                        codec,
                        MAX_OWNER if "through" in p else MAX_MAP,
                    )

    def reduce(self, q, plan, scope, case, end, *, folding=False):
        start = monotonic_ns()
        seq = integer(q["attempt"], 1, MAX_ATTEMPTS)
        owner = integer(q["owner"], 0, plan["fan"] - 1)
        parts = q["parts"]
        from rounds import active, fold, split

        sides = split(q)
        engine = self.zero
        if plan["engine"] == "duckdb":
            check(self.controls, "control disabled")
            engine = copy(control_binary(HERE))
            engine.case = case
        check(plan["image"] == engine.image, "wrong owner image")
        groups, scratch = plan["groups"], scratch_mib(plan)
        disk_limit = run_limit(plan) if "disk" in plan else None
        check(disk_limit is None or owner == self.slot, "disk state cannot move")
        from io import BytesIO

        with (
            TemporaryDirectory(dir=location(plan) or "/tmp") as temp,
            ExitStack() as cleanup,
        ):
            if folding:
                epoch = integer(q["round"])
                check(owner == self.slot, "fold on wrong owner")
                request = digest(encode(q))
                old = self.pieces.retry(scope, epoch, request)
                if old is not None:
                    return [encode(old)]
                rows, saved, metrics = fold(
                    q,
                    engine,
                    sides,
                    lambda entries: self.fetch(
                        scope, entries, end, plan["codec"], q.get("sources")
                    ),
                    Path(temp),
                    lambda: time_left(end),
                )
                pending = {address(scope, p): data for p, data in saved}
                cleanup.callback(release, pending)
                transfers = traffic(scope, active(sides, q), self.slot)
                meta = dict(
                    scope=scope,
                    request=request,
                    prefixes=rows,
                    stats=metrics,
                    consumed=len(parts),
                    transfers=transfers,
                )
                out = encode(meta)
                check(len(out) <= MAX_META, "fold receipt")
                self.pieces.prepare(scope, epoch, pending, meta, disk_limit=disk_limit)
                cleanup.pop_all()
                return [out]
            cap = integer(q["result_limit"], 1, disk_limit or MAX_OWNER)
            if disk_limit is not None:
                sink = Reply(temp, cap, plan["codec"])
                cleanup.callback(sink.close)
            else:
                sink = BytesIO()
            result = Result(sink, cap)
            if "relation" in plan:
                from relation_ops import Shape, duck_owner, native_owner

                feed_ns = 0

                def fetch(entries):
                    nonlocal feed_ns
                    it = iter(self.fetch(scope, entries, end, plan["codec"], q.get("sources")))
                    while True:
                        now = monotonic_ns()
                        packet = next(it, None)
                        feed_ns += monotonic_ns() - now
                        if packet is None:
                            return
                        yield packet

                args = (engine, Shape.decode(plan), sides, fetch)
                opts = (scratch, lambda: time_left(end), result, Path(temp))
                if engine.name == "zero":
                    stats, usage = native_owner(
                        *args, groups, *opts, disk_limit=disk_limit
                    )
                else:
                    stats, usage = duck_owner(*args, *opts, disk_limit=disk_limit)
                seen = stats["consumed"]
                check(seen == len(parts), "short exchange")
            else:
                merger, witness = engine.gather(case.sql, groups, scratch, Path(temp))
                with merger as proc:
                    proc.guard = lambda: time_left(end)
                    proc.send(witness)
                    seen = 0
                    feed_start = monotonic_ns()
                    for seen, raw in enumerate(
                        self.fetch(scope, parts, end, plan["codec"], q.get("sources")), 1
                    ):
                        proc.send(engine.header(seen, len(raw)))
                        proc.send(raw)
                    feed_ns = monotonic_ns() - feed_start
                    check(seen == len(parts), "short exchange")
                    proc.send(engine.close(seen))
                    proc.end()
                    result.receive(proc)
                    stats = engine.stats(
                        proc.complete("owner failed"), seen, groups, scratch
                    )
                    usage = proc.usage
            check(stats["consumed"] == len(parts), "incomplete final partitions")
            stats["consumed"] = seen = q["tasks"]
            check(not case.limit or result.rows <= case.limit, "owner limit")
            if disk_limit is not None:
                part, wire = sink.seal(), sink
            else:
                part, wire = seal(result.dest.getvalue(), plan["codec"])
            meta = dict(
                scope=scope,
                owner=owner,
                slot=self.slot,
                attempt=seq,
                request=digest(encode(q)),
                tasks=seen,
                part=part,
                rows=result.rows,
                usage=usage,
                stats=stats,
                feed_ns=feed_ns,
                transfers=traffic(scope, parts, self.slot),
                owner_ns=monotonic_ns() - start,
            )
            header = encode(meta)
            check(len(header) <= MAX_META, "owner response budget")
            cleanup.pop_all()
            return [header + b"\n", wire]

    def handle(self, path, q, *, fenced=False):
        if path == JOIN:
            check(integer(q["slot"], 0, 3) == self.slot, "wrong join slot")
            self.pieces.join(hexword(q["scope"]), integer(q["round"]))
            return [encode(dict(joined=digest(encode(q)), instance=INSTANCE))]
        if path == PULL:
            return self.pieces.read(hexword(q["scope"]), q["ids"])
        if path == CLEAR:
            scope = hexword(q["scope"])
            self.pieces.clear(scope, fenced=fenced)
            return [encode(dict(released=scope))]
        if path == TRIM:
            token = self.pieces.trim(
                hexword(q["scope"]), integer(q["round"]), q["keep"]
            )
            return [encode(dict(advanced=token))]
        plan = q["plan"]
        case = check_plan(plan)
        scope = digest(encode(plan))
        end = monotonic() + integer(q["ms"], 1, 180000) / 1000
        check(integer(q["slot"], 0, 3) == self.slot, "wrong exchange destination")
        if path == MAP:
            self.pieces.available(scope, integer(q.get("round", 0)))
            return [encode(self.mapped(q, plan, scope, case, end))]
        check(path in (OWNER, FOLD), "unknown operation")
        return self.reduce(q, plan, scope, case, end, folding=path == FOLD)


def serve_request(handler, allowed):
    if handler.path not in allowed or not compare_digest(
        handler.headers.get("Authorization", "").encode(), handler.server.auth
    ):
        return handler.answer(403)
    try:
        identities = handler.headers.get_all(PROCESS)
        if identities is not None and identities != [INSTANCE]:
            raise StateGone("wrong process")
        check(handler.path != JOIN or identities, "join requires a process")
        sizes = handler.headers.get_all("Content-Length") or []
        check(
            len(sizes) == 1 and "Transfer-Encoding" not in handler.headers,
            "invalid frame",
        )
        size = integer(int(sizes[0]), 1, MAX_MESSAGE)
        body = handler.rfile.read(size)
        check(len(body) == size, "short request")
        encoding = handler.headers.get_all("Content-Encoding")
        check(
            not encoding or handler.path in (FOLD, MAP, OWNER),
            "invalid request encoding",
        )
        body = unpack_control(body, encoding, MAX_MESSAGE)
        q = json.loads(body)
        check(
            type(q) is dict and encode(q) == body,
            "invalid request",
        )
        node = handler.server.exchange
        if identities and handler.path not in (JOIN, CLEAR):
            scope = digest(encode(q["plan"])) if "plan" in q else hexword(q["scope"])
            node.pieces.admitted(scope)
        pieces = node.handle(handler.path, q, fenced=bool(identities))
        compressed = False
        if (
            handler.path in (MAP, FOLD)
            and handler.headers.get("Accept-Encoding") == "deflate"
        ):
            short = control_body(pieces[0], MAX_META)
            compressed = len(short) < len(pieces[0])
            pieces = [short]
    except StateGone:
        return handler.answer(410)
    except (TimeoutError, LostWorker, ConnectionError, HTTPException):
        return handler.answer(503)
    except Exception:  # noqa: BLE001 - fail closed at the private HTTP boundary
        # Never disclose raw task data, grants, or addresses in error replies.
        return handler.answer(400)
    try:
        handler.send_response(200)
        if identities:
            handler.send_header(PROCESS, INSTANCE)
        if compressed:
            handler.send_header("Content-Encoding", "deflate")
        handler.send_header("Content-Length", str(sum(map(len, pieces))))
        handler.send_header("Connection", "close")
        handler.send_header("Cache-Control", "no-store")
        handler.end_headers()
        for piece in pieces:
            if isinstance(piece, Reply):
                piece.send(handler.wfile)
            else:
                handler.wfile.write(piece)
    finally:
        for piece in pieces:
            if isinstance(piece, Reply):
                piece.close()
