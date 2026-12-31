"""Transport around the native SQL binder, ordered gather and relational operators.

The normal reader treats counts and answer rows as opaque. The matching
DuckDB control uses group SQL on its own native CSV partitions.
"""

from dataclasses import dataclass
from struct import pack, unpack
from tempfile import TemporaryFile

from cases import Case
from native import Native, counted, image_sha
from peer_spill import BLOCK, External, LocalRun, PacedFile, blocks, paced
from r2_pages import check, hexword, integer
from route_wire import MAX_OWNER, MAX_PIECES, MAX_RANK, Route
from runtime import sql_text

ORDERED_SHA = "6ca031326dedfbbf929cf9c4146cc3e0bd2700145c8865ede7a1bd4b05567ae8"
NDV, UNIQUE, SORT, JOIN, PAIRS, JOIN_OTHER, PAIRS_OTHER = 1, 2, 3, 4, 5, 6, 7
MATCHES, MATCHES_OTHER = 8, 9
INTERSECTION, INTERSECTION_OTHER = 10, 11
INTERSECTION_SIZE, INTERSECTION_SIZE_OTHER = 12, 13
RANKED, RANKED_OTHER = 14, 15


class Kernel(Route):
    program = "relations"
    sha = "2a76b1dfd4d81ce9e25f601cf6327eb3773185c294730deeb3168d187ec7f043"


@dataclass(frozen=True)
class Shape:
    op: int
    left: int
    right: int
    limit: int

    def __post_init__(self):
        integer(self.op, 1, 63)
        integer(self.base, 1, RANKED_OTHER)
        check(self.join or not (self.op & 32), "unexpected right column")
        for key in (self.left, self.right):
            integer(key, -(1 << 31), (1 << 31) - 1)
        integer(self.limit, 0, (1 << 31) - 1)
        check(self.join or self.right == 0, "unexpected right input")
        check(not self.scalar or self.limit == 0, "no scalar limit")
        check(not self.ranked or self.limit <= 131072, "rank limit")

    @property
    def base(self):
        # The binder sets bit four for the left value column and
        # bit five for the right. The low nibble is the operator.
        return self.op & 15

    def case(self, side):
        key = self.sources[integer(side, 0, len(self.sources) - 1)]
        return Case(
            key, True, column="value_count" if self.op & (16 << side) else "cell_id"
        )

    @property
    def join(self):
        return self.base >= JOIN

    @property
    def two_tables(self):
        return self.base in (
            JOIN_OTHER,
            PAIRS_OTHER,
            MATCHES_OTHER,
            INTERSECTION_OTHER,
            INTERSECTION_SIZE_OTHER,
            RANKED_OTHER,
        )

    @property
    def ranked(self):
        return self.base in (RANKED, RANKED_OTHER)

    @property
    def scalar(self):
        return self.base in (
            NDV,
            PAIRS,
            PAIRS_OTHER,
            INTERSECTION_SIZE,
            INTERSECTION_SIZE_OTHER,
        )

    @property
    def distinct_join(self):
        return self.base in (
            INTERSECTION,
            INTERSECTION_OTHER,
            INTERSECTION_SIZE,
            INTERSECTION_SIZE_OTHER,
        )

    @property
    def expanded(self):
        return self.base in (SORT, MATCHES, MATCHES_OTHER)

    @property
    def keys(self):
        return (self.left, self.right) if self.join else (self.left,)

    @property
    def shared(self):
        # Equal filter literals suffice only for a self-join with the
        # identical projected column from the same pinned snapshot.
        same_column = bool(self.op & 16) == bool(self.op & 32)
        return (
            self.join
            and not self.two_tables
            and self.left == self.right
            and same_column
        )

    @property
    def sources(self):
        return (self.left,) if self.shared else self.keys

    def plan(self, jobs):
        return dict(
            op=self.op,
            keys=list(self.keys),
            jobs=jobs,
            limit=self.limit,
            kernel=Kernel.sha,
            ordered=ORDERED_SHA,
        )

    @staticmethod
    def decode(plan):
        op = plan["relation"]
        check(
            set(op) == {"op", "keys", "jobs", "limit", "kernel", "ordered"}
            and op["kernel"] == Kernel.sha
            and op["ordered"] == ORDERED_SHA,
            "operator version",
        )
        keys = op["keys"]
        check(type(keys) is list and len(keys) in (1, 2), "input count")
        shape = Shape(op["op"], keys[0], keys[1] if len(keys) > 1 else 0, op["limit"])
        check(
            list(shape.keys) == keys and plan["case"] == [keys[0], True, shape.limit],
            "query shape",
        )
        jobs = op["jobs"]
        check(
            type(jobs) is list and len(jobs) == len(set(jobs)) == len(shape.sources),
            "input jobs",
        )
        for job in jobs:
            hexword(job)
        return shape


def envelope(mode, fan, limit, style, sizes):
    return pack("<8Q", mode, fan, limit, style, *sizes, *([0] * (4 - len(sizes))))


def bind(folder, sql, work):
    raw = sql_text(sql).encode()
    with TemporaryFile(dir=work) as src:
        src.write(envelope(9, 1, 0, 0, [len(raw)]))
        src.write(raw)
        with Kernel(folder, src) as proc:
            out = proc.exact(32, "unsupported distributed SQL")
            check(
                not proc.read(1) and not proc.complete("unsupported distributed SQL"),
                "unsupported distributed SQL",
            )
            return Shape(*unpack("<4q", out))


def finish(folder, src, sizes, shape, result, *, disk_limit=None, guard=None):
    cap = MAX_RANK if disk_limit is None else disk_limit
    check(
        len(sizes) in (1, 2, 4) and src.tell() == 64 + sum(sizes) <= cap + 64,
        "final spool",
    )
    if shape.ranked and disk_limit is None:
        from route_wire import merge

        return merge(folder, src, sizes, shape.limit, result)
    mode = 8 if shape.scalar else 3
    style = (
        2
        if shape.expanded
        else int(not shape.scalar and (shape.base == UNIQUE or shape.distinct_join))
    )
    if shape.ranked:
        style = 3
    src.seek(0)
    src.write(envelope(mode, len(sizes), shape.limit, style, sizes))
    kernel = External if disk_limit is not None else Kernel
    with kernel(folder, src, guard) as proc:
        result.receive(proc)
        check(not proc.complete("invalid relational streams"), "unexpected diagnostic")
        return proc.usage


def merge_runs(folder, work, bodies, n, guard, dest, cap, disk_limit, *, final=None):
    """Frame sorted partials. Only the native merge reads keys and counts."""
    integer(n, 0, MAX_PIECES)
    if final is None:
        start = dest.tell()
        check(start + 48 <= cap, "no room for grouped header")
        style, limit = 0, 0
    else:
        check(not final.join, "joined inputs must remain separate")
        style, limit = (1 if final.scalar else 2), final.limit
    with PacedFile(TemporaryFile(dir=work)) as src:
        src.write(envelope(12, 1, limit, style, [n]))
        seen = total = 0
        for seen, raw in enumerate(bodies, 1):
            total += len(raw)
            check(seen <= n and total <= disk_limit, "group input allowance")
            src.write(pack("<Q", len(raw)))
            for block in blocks(raw):
                guard()
                check(src.write(block) == len(block), "short merge input")
        size = src.tell()
        check(seen == n and size == 64 + 8*n + total, "missing merge input")
        stats = dict(consumed=n, runs=0, written=size, read=size, peak_scratch=size,
                     peak_keys=0, passes=1, groups=0)
        if final is not None:
            # Count or stream straight to the private reply. No intermediate
            # run, even for a complete ORDER BY or a very large distinct set.
            with External(folder, src, guard) as proc:
                dest.receive(proc)
                check(not proc.complete("final sorted merge failed"), "merge diagnostic")
            return stats, 0, proc.usage
        # The kernel discovers the final cardinality only after writing
        # every pair. Keep its last 48 bytes for the reserved header.
        trailer = b""
        check(dest.write(bytes(48)) == 48, "reserve header")
        with External(folder, src, guard) as proc:
            while raw := proc.read(BLOCK):
                chunk = trailer + raw
                trailer = chunk[-48:]
                if len(chunk) > 48:
                    data = chunk[:-48]
                    check(dest.tell()+len(data) <= cap, "group output allowance")
                    check(dest.write(data) == len(data), "short merge output")
            check(not proc.complete("sorted merge failed"), "merge diagnostic")
    length = dest.tell() - start
    check(len(trailer) == 48 and (length-48) % 16 == 0, "short merge body")
    if isinstance(dest, LocalRun):
        check(start == 0, "nonempty local run")
        dest.put_header(trailer, guard)
    else:
        dest.seek(start)
        check(dest.write(trailer) == 48, "short grouped header")
        dest.seek(start+length)
    stats["groups"] = (length-48)//16
    return stats, length, proc.usage


def ordered(
    folder,
    work,
    engine,
    key,
    bodies,
    n,
    groups,
    scratch,
    guard,
    dest,
    *,
    cap=MAX_OWNER + 64,
    disk_limit=None,
):
    if disk_limit is not None:
        return merge_runs(folder, work, bodies, n, guard, dest, cap, disk_limit)
    start = dest.tell()
    args = [
        folder / "ordered",
        "--sql",
        Case(key, True).sql,
        str(groups),
        str(scratch),
        work,
        "1",
    ]
    with Native(args, guard=guard) as proc:
        proc.send(counted([folder / "empty.parquet"]))
        seen = 0
        for seen, raw in enumerate(bodies, 1):
            proc.send(engine.header(seen, len(raw)))
            for chunk in blocks(raw):
                guard()
                proc.send(chunk)
        check(seen == n, "missing partition")
        proc.send(engine.close(n))
        proc.end()
        while raw := proc.read(65536):
            check(dest.tell() + len(raw) <= cap, "ordered data budget")
            check(dest.write(raw) == len(raw), "short write")
        stats = engine.stats(proc.complete("group merge failed"), n, groups, scratch)
    length = dest.tell() - start
    check(length >= 48 and (length - 48) % 16 == 0, "bad ordered stream")
    return stats, length, proc.usage


def rank_products(
    engine, shape, body, groups, scratch, guard, result, work, *, disk_limit=None
):
    """Rank an entire owner's checked products through the ordinary spillable gatherer."""
    length = body.tell()
    cap = MAX_OWNER if disk_limit is None else disk_limit
    check(48 <= length <= cap and (length - 48) % 16 == 0, "rank input length")
    body.seek(0)
    # The counted body on the wire always names its one key cell_id.
    # The planner has already selected the source column separately.
    sql = Case(shape.left, True, shape.limit).sql
    proc, witness = engine.gather(sql, groups, scratch, work)
    proc.guard = guard
    with proc:
        proc.send(witness)
        proc.send(engine.header(1, length))
        left = length
        if disk_limit is not None:
            # The external operator writes its own counted header last.
            # Move those 48 opaque bytes ahead of the aligned pairs.
            left -= 48
            body.seek(left)
            header = body.read(48)
            check(len(header) == 48, "missing rank trailer")
            proc.send(header)
            body.seek(0)
        while left:
            guard()
            raw = body.read(min(BLOCK, left))
            check(raw, "short rank spool")
            proc.send(raw)
            left -= len(raw)
        proc.send(engine.close(1))
        proc.end()
        result.receive(proc)
        stats = engine.stats(proc.complete("join ranking failed"), 1, groups, scratch)
    return stats, proc.usage


def native_owner(
    engine,
    shape,
    parts,
    fetch,
    groups,
    scratch,
    guard,
    result,
    work,
    *,
    disk_limit=None,
):
    cap = MAX_OWNER if disk_limit is None else disk_limit
    kernel = Kernel if disk_limit is None else External
    folder = engine.binaries
    check(image_sha(folder / "ordered") == ORDERED_SHA, "wrong ordered executable")
    if disk_limit is not None and not shape.join:
        (side,) = parts
        stats, _, metrics = merge_runs(folder, work, fetch(side), len(side), guard, result,
                                       cap, disk_limit, final=shape)
        return dict(stats, spool=0, streamed=True), metrics
    sizes = []
    stages = []
    costs = []
    with paced(TemporaryFile(dir=work), disk_limit is not None) as src:
        src.write(bytes(64))
        for key, side in zip(shape.sources, parts, strict=True):
            stats, n, info = ordered(
                folder,
                work,
                engine,
                key,
                fetch(side),
                len(side),
                groups,
                scratch,
                guard,
                src,
                cap=cap + 64,
                disk_limit=disk_limit,
            )
            sizes.append(n)
            stages.append(stats)
            costs.append(info)
        if shape.join:
            mode = 5 if shape.scalar else 6
        else:
            mode = 4 if shape.scalar else 7
        if shape.shared:
            mode += 5
        src.seek(0)
        if shape.ranked:
            # Mode 6 or 11, style 2. Emit every key once before ranking.
            # Each output key has a distinct row in the left input.
            src.write(envelope(mode, 1, 0, 2, sizes))
            with paced(TemporaryFile(dir=work), disk_limit is not None) as body:
                with kernel(folder, src, guard) as proc:
                    while raw := proc.read(65536):
                        check(
                            body.tell() + len(raw) <= sizes[0]
                            and body.write(raw) == len(raw),
                            "join product spool",
                        )
                    check(not proc.complete("join product failed"), "join diagnostic")
                # Kernel closes its source on exit, before opening the ranker.
                guard()
                rank, cost = rank_products(
                    engine,
                    shape,
                    body,
                    groups,
                    scratch,
                    guard,
                    result,
                    work,
                    disk_limit=disk_limit,
                )
                # The ranking body is local work, not another map task.
                stages.append(dict(rank, consumed=0, groups=0))
                costs.append(cost)
        else:
            src.write(envelope(mode, 1, shape.limit, int(shape.distinct_join), sizes))
            with kernel(folder, src, guard) as proc:
                result.receive(proc)
                check(not proc.complete("owner relation failed"), "owner diagnostic")
    usage = {
        k: sum(d[k] for d in stages)
        for k in ("consumed", "runs", "read", "written", "groups")
    }
    usage.update(
        {k: max(d[k] for d in stages) for k in ("peak_scratch", "peak_keys", "passes")}
    )
    usage["spool"] = sum(sizes)
    costs.append(proc.usage)
    # Components execute one at a time. This is peak native-process RSS,
    # separate from the total memory.peak captured for each container.
    metrics = {
        k: sum(c[k] for c in costs) for k in ("user_us", "system_us", "ns", "rc")
    }
    metrics["rss_kib"] = max(c["rss_kib"] for c in costs)
    return usage, metrics


def duck_owner(
    engine, shape, parts, fetch, scratch, guard, result, work, *, disk_limit=None
):
    cap = MAX_OWNER if disk_limit is None else disk_limit
    from duck_control import db_args, literal

    inputs = []
    seen = spool = 0
    for i, side in enumerate(parts):
        path = work / f"side-{i}.csv"
        with paced(path.open("xb"), disk_limit is not None) as fp:
            received = 0
            for raw in fetch(side):
                spool += len(raw)
                check(spool <= cap, "input spool")
                for chunk in blocks(raw):
                    guard()
                    check(fp.write(chunk) == len(chunk), "short control spool")
                received += 1
            check(received == len(side), "missing control partition")
        seen += received
        inputs.append(
            f"read_csv({literal(str(path))},header=false,auto_detect=false,parallel=false,"
            "delim=',',nullstr='NULL',columns={'cell_id':'INTEGER','n':'UBIGINT'})"
            if path.stat().st_size
            else "(SELECT NULL::INTEGER cell_id, 0::UBIGINT n WHERE false)"
        )
    left = inputs[0]
    if shape.join:
        right = (
            "SELECT cell_id,x AS y FROM a"
            if shape.shared
            else f"SELECT cell_id,sum(n) y FROM {inputs[1]} GROUP BY 1"
        )
        sql = (
            f"WITH a AS (SELECT cell_id,sum(n) x FROM {left} GROUP BY 1),"
            f" b AS ({right}) "
        )
        if shape.distinct_join:
            sql += "SELECT count(*)" if shape.scalar else "SELECT a.cell_id,1::UBIGINT"
        else:
            sql += (
                "SELECT coalesce(sum(x*y),0)::UBIGINT"
                if shape.scalar
                else "SELECT a.cell_id,(x*y)::UBIGINT"
            )
        sql += " FROM a JOIN b ON a.cell_id=b.cell_id"
    elif shape.scalar:
        sql = f"SELECT count(DISTINCT cell_id) FROM {left}"
    else:
        sql = f"SELECT cell_id,sum(n)::UBIGINT FROM {left} GROUP BY 1"
    if not shape.scalar:
        sql += (
            " ORDER BY 2 DESC,1 NULLS LAST"
            if shape.ranked
            else " ORDER BY 1 NULLS LAST"
        )
    if shape.limit:
        sql += f" LIMIT {shape.limit}"
    if disk_limit is not None:
        # Leave room in the 256 MiB slot for the interpreter, messages,
        # untracked allocations and kernel buffers while spilling.
        # COPY streams directly to the pipe, avoiding display buffering for
        # multi-million-row intermediate results.
        sql = sql.replace("auto_detect=false,", "auto_detect=false,buffer_size=262144,max_line_size=4096,")
        sql = "SET memory_limit='80MiB'; COPY (" + sql + ") TO STDOUT (FORMAT CSV, HEADER false, NULL 'NULL')"
    with Native(
        db_args(engine.db, sql, scratch=scratch, work=work), guard=guard
    ) as proc:
        proc.end()
        result.receive(proc)
        check(not proc.complete("control owner failed"), "DuckDB diagnostic")
    return dict(consumed=seen, spool=spool), proc.usage
