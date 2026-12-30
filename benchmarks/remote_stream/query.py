"""Bounded remote query transport. Fold all files in one native invocation."""

import os
import resource
import sys
import tempfile
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from time import monotonic_ns as clock

from project_footer import Groups
from r2_pages import GROUP_CAP, MIB, Directory, check, chunks, integer
from runtime import (
    DB,
    EMPTY,
    GUEST,
    SHARED,
    Planner,
    Process,
    Reader,
    Result,
    project,
    sql_text,
)


@dataclass(frozen=True)
class Options:
    engine: str = "zero"
    scan: bool = False
    groups: int = 8192
    scratch_mib: int = 256
    data_mib: int = 8192
    reads: int = 65536
    index_mib: int = 256
    index_gets: int = 16384
    index_window: int = 6
    cache_pages: int = 8
    workers: int = 6
    frame: int = 8
    result_mib: int = 256
    stage_mib: int = 8192
    data_cache_mib: int = 0
    prefetch_files: bool = False

    def __post_init__(self):
        check(self.engine in ("zero", "duckdb", "duckbatch", "plan"), "unknown engine")
        check(type(self.scan) is bool, "bad scan choice")
        check(type(self.prefetch_files) is bool, "bad range scheduling choice")
        check(
            not (self.prefetch_files and self.data_cache_mib),
            "file prefetch requires projection reuse to be disabled",
        )
        integer(self.groups, 1, 131072)
        for x in (self.data_mib, self.index_mib, self.result_mib, self.stage_mib):
            integer(x, 1, (1 << 43) - 1)
        integer(self.scratch_mib, 0, (1 << 43) - 1)
        integer(self.reads, 1)
        integer(self.index_gets, 1)
        integer(self.index_window, 1, 16)
        integer(self.cache_pages, 0, 32)
        integer(self.workers, 1, 16)
        integer(self.frame, 1, 64)
        integer(self.data_cache_mib, 0, 32)


def rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return (value + 1023) // 1024 if sys.platform == "darwin" else value


def write_at(fd, pos, data):
    view = memoryview(data)
    while view:
        n = os.pwrite(fd, view, pos)
        check(n > 0, "short projected write")
        pos += n
        view = view[n:]


class Slots:
    def __init__(self, wire, folder, opts, pool):
        self.wire, self.folder, self.opts, self.pool = wire, folder, opts, pool
        self.base = GUEST + "/" + folder.name
        self.live = self.peak = self.live_bytes = self.peak_bytes = 0
        self.cache = {}
        self.cached = self.cache_peak = self.cache_hits = 0
        self.bytes = self.gets = 0
        self.pending = deque()
        self.todo = iter(())
        self.peak_pending = self.reserved = self.peak_reserved = 0
        self.used = {}

    def more(self):
        item = next(self.todo, None)
        if item is None:
            return
        obj, a, b = item
        check(len(self.pending) < self.opts.workers and 0 < b - a <= GROUP_CAP, "data queue capacity")
        self.gets += 1
        self.bytes += b - a
        self.reserved += b - a
        self.peak_reserved = max(self.peak_reserved, self.reserved)
        self.pending.append((item, self.pool.submit(self.wire.span, obj, a, b, "data")))
        self.peak_pending = max(self.peak_pending, len(self.pending))

    def start(self, requests):
        check(not self.pending and not self.reserved, "undrained data requests")
        self.todo = iter(requests)
        for _ in range(self.opts.workers):
            self.more()

    def windows(self, items):
        if not self.opts.prefetch_files:
            yield from items
            return
        # One native range frame covers exactly this many candidate files
        # except for the last partial frame. Only request approved ranges.
        # No file gets an extra queue or a staging slot until its turn.
        for frame in chunks(items, self.opts.frame):
            self.start((entry[1], a, b) for entry in frame for a, b in entry[-1])
            yield from frame
            check(not self.pending and not self.reserved, "unfinished range frame")
            del frame

    def fetch(self, fd, obj, blocks, checked):
        # At most W response bodies can be held even if every worker
        # finishes as the caller is blocked on disk. Hash the exact covered
        # groups, including every group in a coalesced response.
        if not self.opts.prefetch_files:
            self.start((obj, a, b) for a, b in blocks)
        verified = 0
        for a, b in blocks:
            check(self.pending, "missing range response")
            key, task = self.pending.popleft()
            check(key == (obj, a, b), "range response out of order")
            raw = task.result()
            check(len(raw) == b - a, "truncated Parquet range")
            for lo, hi, _, h in checked:
                if a <= lo and hi <= b:
                    check(sha256(memoryview(raw)[lo - a : hi - a]).digest() == h, "group content mismatch")
                    verified += 1
            write_at(fd, a, raw)
            del task, raw
            self.reserved -= b - a
            self.more()
        check(verified == len(checked), "missing range verification")

    def materialize(self, serial, item):
        i, obj, tail, spans, chosen, blocks = item
        # Optional immutable projection reuse for physical aliases. The
        # key covers object version, exact projection and checked footer.
        # Never deduplicate logical rows. Every occurrence reaches SQL.
        stable = (obj, tail, tuple(spans), tuple(chosen), tuple(blocks))
        if stable in self.cache:
            self.cache_hits += len(blocks)
            return self.cache[stable], True
        reserve = len(self.cache) < 64 and self.cached + obj.size <= self.opts.data_cache_mib * MIB
        # DuckDB direct is a staged control with a byte and file ceiling.
        # The streaming path uses exactly two reusable slots.
        duck = self.opts.engine == "duckdb"
        slot = serial if duck else serial % 2
        check(
            (duck and self.live < 4096 or not duck and self.live < 2)
            and self.live_bytes + obj.size <= self.opts.stage_mib * MIB,
            "projection staging budget",
        )
        # A guest can retain a virtiofs mapping of a truncated host inode.
        # Recycle the capacity, never the name or inode of the last file.
        name = f"{serial:016d}.parquet"
        path = self.folder / name
        check(slot not in self.used, "attempted early reuse")
        fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600)
        try:
            writer = Groups(tail, [s[2] for s in spans])
            reduced = writer.choose(chosen)
            check(len(reduced) <= len(tail), "larger projected footer")
            write_at(fd, 0, b"PAR1")
            write_at(fd, obj.size - len(tail), reduced)
            self.fetch(fd, obj, blocks, [spans[j] for j in chosen])
        finally:
            os.close(fd)
        size = obj.size - len(tail) + len(reduced)
        remote_path = self.base + "/" + name
        self.live_bytes += size
        self.peak_bytes = max(self.peak_bytes, self.live_bytes)
        if reserve:
            self.cache[stable] = remote_path
            self.cached += size
            self.cache_peak = self.cached
        else:
            self.live += 1
            self.peak = max(self.peak, self.live)
            if not duck:
                self.used[slot] = size
        return remote_path, reserve

    def release(self, serial):
        # Only a matching, successful acknowledgement permits truncation.
        slot = serial % 2
        path = self.folder / f"{serial:016d}.parquet"
        os.truncate(path, 0)
        path.unlink()
        self.live_bytes -= self.used.pop(slot)
        self.live -= 1


def direct_duck(sql, source, result, *, via_list=False):
    # A direct single query. No per-batch ranking or host-side reduction.
    check(source.startswith(GUEST + "/") and "'" not in source, "unexpected DuckDB path")
    setup = "SET threads=1; SET memory_limit='128MiB'; SET preserve_insertion_order=false; "
    if via_list:
        setup += (
            "SET VARIABLE paths=(SELECT list(p) FROM read_csv('"
            + source
            + "',auto_detect=false,header=false,columns={'p':'VARCHAR'})); "
        )
        arg = "getvariable('paths')"
    else:
        arg = "'" + source + "'"
    statement = setup + f"CREATE TEMP VIEW t AS SELECT * FROM read_parquet({arg}); " + sql_text(sql)
    with Process(
        [DB, "-batch", "-noheader", "-csv", "-nullvalue", "NULL", ":memory:", "-c", statement]
    ) as db:
        db.end()
        result.receive(db)
        check(not db.complete(), "DuckDB diagnostic")
        return db.usage


def run(wire, ticket, sql, opts=Options(), output=None, *, report=None):
    """Use a private scratch file for output. Publish it only on success.

    The guest may still report a failed final write or a failed close after
    sending CSV. A caller must discard its scratch file on any exception.
    cli.py owns that file and copies it to stdout only after this returns.
    """
    check(ticket["mode"] == wire.mode, "ticket belongs to another backend")
    start = clock()
    before = rss()
    result = Result(output, opts.result_mib * MIB)
    summary = dict(engine=opts.engine, scan=opts.scan, mode=wire.mode, before_kib=before)
    plan_only = opts.engine == "plan"
    first = 0
    files = groups = 0
    plan_hash = sha256()
    with ExitStack() as stack:
        directory = Directory(
            wire, ticket, byte_limit=opts.index_mib * MIB, get_limit=opts.index_gets, cache=opts.cache_pages
        )
        summary.update(inventory=directory.count, physical=not directory.alias)
        z = stack.enter_context(Planner(sql))
        z.bind(ticket["identity"], directory.meta, opts.data_mib * MIB, opts.reads)
        pool = None
        if not plan_only or opts.index_window > 1:
            pool = stack.enter_context(ThreadPoolExecutor(max_workers=opts.workers))
        if not plan_only:
            folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="scan-", dir=SHARED)))
            slots = Slots(wire, folder, opts, pool)
        reader = None
        if opts.engine == "zero":
            reader = stack.enter_context(Reader(sql, opts.groups, opts.scratch_mib))
        elif opts.engine == "duckbatch":
            from duck_batches import Batches

            reader = stack.enter_context(Batches(sql))
        pending, stable = None, []
        ordered = None
        if opts.engine == "duckdb" and opts.data_cache_mib:
            ordered = stack.enter_context((folder / "list").open("wb"))
        items = project(
            directory,
            z,
            scan=opts.scan,
            frame=opts.frame,
            pool=pool,
            index_window=min(opts.index_window, opts.workers),
        )
        if not plan_only:
            items = slots.windows(items)
        for item in items:
            i, obj, _, _, selected, blocks = item
            plan_hash.update(i.to_bytes(8, "little"))
            plan_hash.update(bytes.fromhex(obj.sha))
            plan_hash.update(sum(1 << j for j in selected).to_bytes(8, "little"))
            groups += len(selected)
            if not plan_only:
                path, reusable = slots.materialize(files, item)
                if reader:
                    if pending is not None:
                        reader.release()
                        slots.release(pending)
                        pending = None
                    if reusable:
                        stable.append(path)
                    if stable and (not reusable or len(stable) == opts.frame):
                        reader.immutable(stable)
                        stable.clear()
                    if not reusable:
                        reader.submit(path)
                        pending = files
                elif ordered:
                    line = path.encode() + b"\n"
                    check(
                        ordered.tell() + len(line) + slots.live_bytes <= opts.stage_mib * MIB,
                        "list staging budget",
                    )
                    check(ordered.write(line) == len(line), "short DuckDB list")
            files += 1
            if report and (
                directory.count <= 64
                or files & (files - 1) == 0
                or (directory.count <= 8192 and files % 256 == 0)
                or files % (25000 if opts.engine == "duckbatch" else 100000) == 0
            ):
                report(
                    dict(
                        files=files,
                        groups=groups,
                        ns=clock() - start,
                        host_kib=rss(),
                        index_gets=directory.gets,
                        index_bytes=directory.size,
                        data_bytes=slots.bytes if not plan_only else 0,
                        physical_gets=slots.gets if not plan_only else 0,
                    )
                )
            if not first:
                first = clock() - start
                summary.update(first_index_gets=directory.gets, first_index_bytes=directory.size)
        z.finish()
        summary.update(
            key=z.key,
            projection=z.mode,
            files=files,
            groups=groups,
            plan_sha=plan_hash.hexdigest(),
            planned_bytes=z.size,
            planned_gets=z.gets,
            index_bytes=directory.size,
            index_gets=directory.gets,
            decoded_cache=directory.peak,
            largest_page=directory.high,
            first_ns=first,
            peak_index_pending=directory.pending_peak,
            planner=z.usage,
        )
        if reader:
            if not files:
                reader.submit(EMPTY)
                reader.release()
            elif pending is not None:
                reader.release()
                slots.release(pending)
            if stable:
                reader.immutable(stable)
            summary["stats"] = reader.finish(result)
            summary["sql"] = reader.usage
        elif not plan_only:
            if ordered:
                ordered.flush()
            source = slots.base + ("/list" if ordered else "/*.parquet")
            summary["sql"] = direct_duck(
                sql, source if files else EMPTY, result, via_list=bool(ordered and files)
            )
        if not plan_only:
            check(not slots.pending and not slots.reserved, "unconsumed data responses")
            check(slots.bytes <= z.size and slots.gets + slots.cache_hits == z.gets, "data charge")
            summary.update(
                answer=result.summary(),
                data_bytes=slots.bytes,
                data_gets=slots.gets,
                peak_slots=slots.peak,
                peak_stage=slots.peak_bytes,
                peak_pending=slots.peak_pending,
                peak_range_bytes=slots.peak_reserved,
                cache_hits=slots.cache_hits,
                cache_bytes=slots.cache_peak,
                cache_objects=len(slots.cache),
            )
            # Release backing storage before unlink on a shared mount.
            if not reader:
                for file in folder.iterdir():
                    os.truncate(file, 0)
    summary.update(ns=clock() - start, host_kib=rss(), options=asdict(opts))
    return summary
