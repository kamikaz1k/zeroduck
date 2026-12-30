"""Transport for two packed ZeroLang images. Carries SQL bytes, never parses
SQL, evaluates a row, combines partial answers, or chooses a predicate.
"""

import os
import select
import subprocess
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from struct import Struct, pack, unpack
from tempfile import TemporaryFile
from uuid import UUID

from r2_pages import MIB, check, chunks, hexword, integer

ROOT = Path(__file__).resolve().parent.parent.parent
SHARED = ROOT / ".build/vm-input/remote"
GUEST = "/inputs/remote"
DB = "/store/parquet/duckdb"
HEADER = Struct("<II")
BOUND = Struct("<ii")
BIT = Struct("<QII")
GROUP = Struct("<5Q")
RANGE = Struct("<3Q")
MAX_FRAME = 16384
MAX_FILES = 64
SCHEMA = GUEST + "/schema.parquet"
EMPTY = GUEST + "/empty.parquet"


def ident(d):
    integer(d["sequence"], 1)
    check(isinstance(d["snapshot"], str) and d["snapshot"] == str(int(d["snapshot"])), "snapshot number")
    return (
        UUID(d["uuid"]).bytes
        + pack("<QQ", integer(int(d["snapshot"]), 1), d["sequence"])
        + bytes.fromhex(hexword(d["manifest"]))
    )


def sql_text(sql):
    check(isinstance(sql, str) and 0 < len(sql.encode()) <= 8192 and "\0" not in sql, "bad SQL frame")
    return sql


class Process:
    def __init__(self, args):
        core = integer(int(os.environ.get("ZD_REMOTE_CPU", "0")), 0, 7)
        cmd = [
            "container",
            "exec",
            "-i",
            "zerolang-parquet",
            "taskset",
            "-c",
            str(core),
            "bash",
            "/scripts/remote_stream/measure.sh",
            *args,
        ]
        self._start(cmd)

    def _start(self, cmd):
        self.errors = TemporaryFile()
        try:
            self.p = subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.errors, bufsize=0
            )
        except BaseException:
            self.errors.close()
            raise
        self.usage = None

    def send(self, buf):
        part = memoryview(buf)
        while part:
            check(select.select([], [self.p.stdin], [], 120)[1], "guest write deadline")
            n = os.write(self.p.stdin.fileno(), part[:32768])
            check(n > 0, "guest input closed")
            part = part[n:]

    def read(self, n):
        check(select.select([self.p.stdout], [], [], 900)[0], "guest output deadline")
        return os.read(self.p.stdout.fileno(), n)

    def exact(self, n, failure="guest refused or incomplete frame"):
        out = bytearray()
        while len(out) < n:
            block = self.read(n - len(out))
            if not block:
                raise ValueError(failure() if callable(failure) else failure)
            out.extend(block)
        return bytes(out)

    def end(self):
        self.p.stdin.close()

    def complete(self, failure="guest exited unsuccessfully"):
        check(self.p.wait(timeout=30) == 0, failure)
        self.errors.seek(0)
        stats = self.errors.read(8193)
        check(len(stats) <= 8192, "guest errors")
        lines = stats.splitlines()
        check(lines and lines[-1].startswith(b"usage "), "missing guest meter")
        fields = tuple(map(int, lines[-1][6:].split(b",")))
        check(len(fields) == 5 and fields[0] == 0 and min(fields) >= 0, "guest measurement")
        self.usage = dict(zip(("rc", "ns", "user_us", "system_us", "rss_kib"), fields))
        return lines[:-1]

    def __enter__(self):
        return self

    def __exit__(self, typ, value, trace):
        try:
            self.p.stdin.close()
            self.p.stdout.close()
            try:
                self.p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.p.terminate()
                try:
                    self.p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.p.kill()
                    self.p.wait(timeout=10)
        finally:
            self.errors.close()
        if typ is None:
            check(self.usage is not None, "guest result not committed")


class Planner(Process):
    schema = SCHEMA

    def __init__(self, sql):
        super().__init__([GUEST + "/plan", "--sql", sql_text(sql), "1", "0", "/tmp"])

    def bind(self, target, meta, data_limit, reads):
        self.send(f"1\n{self.schema}\n".encode())
        self.key, self.mode = unpack(
            "<iI",
            self.exact(
                8, "SQL binding failed. Check the prepared schema and the single feature_id equality."
            ),
        )
        check(self.mode in (1, 2, 3, 4), "unexpected projection")
        require = ident(target)
        self.limit = integer(data_limit, 1)
        self.reads = integer(reads, 1)
        self.size = self.gets = 0
        # No inference from a lagging root. This view must cover the exact
        # pin. Explicitly uncovered groups live in a mandatory stream.
        self.send(
            require * 2
            + ident(meta["identity"])
            + pack("<4Q", meta["identity"]["field"], meta["groups"], data_limit, reads)
        )
        check(self.exact(8) == bytes(8), "unexpected lag")
        self.send(HEADER.pack(5, 1) + pack("<QIII12x", 0, 1, 0, 0))
        check(self.exact(8) == bytes(8), "unexpected wait")

    def select(self, op, records, n):
        check(op in (2, 4) and 1 <= n <= MAX_FRAME, "selection frame")
        self.send(HEADER.pack(op, n) + records)
        keep = self.exact(n)
        check(max(keep) <= 1, "malformed choice")
        return keep

    def bounds(self, values):
        flags = self.select(2, b"".join(BOUND.pack(r[0], r[1]) for r in values), len(values))
        return (v for v, hit in zip(values, flags, strict=True) if hit)

    def range_frame(self, groups):
        check(1 <= len(groups) <= MAX_FRAME, "range frame")
        self.send(HEADER.pack(6, len(groups)) + b"".join(GROUP.pack(*g) for g in groups))
        (n,) = unpack(
            "<Q",
            self.exact(
                8,
                f"Range planning stopped after {self.gets} of {self.reads} reads and "
                f"{self.size} of {self.limit} bytes. Check the range descriptors and transfer limits.",
            ),
        )
        check(1 <= n <= len(groups), "bad range count")
        rows = list(RANGE.iter_unpack(self.exact(n * RANGE.size)))
        self.size += sum(b - a for _, a, b in rows)
        self.gets += n
        check(self.size <= self.limit and self.gets <= self.reads, "transfer quota")
        return rows

    def finish(self):
        self.send(HEADER.pack(7, 0))
        self.end()
        total, left = unpack("<QQ", self.exact(16))
        check(total == self.size and left == self.reads - self.gets, "range accounting")
        check(not self.read(1) and not self.complete(), "trailing planner output")


def merged(directory, planner, scan):
    """Two monotone streams. Keep mandatory and indexed bits distinct."""
    if scan:
        for i in range(directory.count):
            yield i, 0, None
        return
    posts = directory.records("hits", planner.bounds)
    forced = directory.records("scan", iter)
    a, b = next(posts, None), next(forced, None)
    while a or b:
        if not b or a and a[0] < b[0]:
            yield a[0], a[1], 0
            a = next(posts, None)
        elif not a or b[0] < a[0]:
            yield b[0], 0, b[1]
            b = next(forced, None)
        else:
            check(not a[1] & b[1], "ambiguous coverage")
            yield a[0], a[1], b[1]
            a, b = next(posts, None), next(forced, None)


def project_batch(directory, z, batch, pool=None, index_window=1):
    """A frame never splits a file. Slot and byte decisions are native."""
    bits = bytearray()
    frames = []
    slots = directory.window([i for i, _, _ in batch], pool, index_window)
    for (i, hit, required), (obj, tail, spans) in zip(batch, slots, strict=True):
        n = len(spans)
        if required is None:
            required = (1 << n) - 1
        check(0 < (hit | required) < (1 << n), "invalid selection mask")
        for j in range(n):
            bits.extend(BIT.pack(hit, j, 2 if (required >> j) & 1 else 0))
        frames.append((i, obj, tail, spans))
    flags = z.select(4, bits, len(bits) // BIT.size)
    pos = 0
    files, groups = [], []
    for i, obj, tail, spans in frames:
        selected = []
        for j, (a, b, _, _) in enumerate(spans):
            if flags[pos]:
                groups.append((i, j, obj.size, a, b))
                selected.append(j)
            pos += 1
        check(selected, "empty selected file")
        files.append((i, obj, tail, spans, selected))
    ranges = z.range_frame(groups)
    for record, (address, pieces) in zip(files, groupby(ranges, lambda r: r[0]), strict=True):
        i, obj, tail, spans, selected = record
        blocks = [(a, b) for _, a, b in pieces]
        check(
            address == i
            and all(4 <= a < b <= obj.size - len(tail) for a, b in blocks)
            and all(u[1] <= v[0] for u, v in zip(blocks, blocks[1:])),
            "wrong file range",
        )
        check(
            all(any(a <= spans[j][0] and spans[j][1] <= b for a, b in blocks) for j in selected),
            "uncovered group extent",
        )
        yield (*record, blocks)


def project(directory, z, scan=False, frame=8, pool=None, index_window=1):
    for batch in chunks(merged(directory, z, scan), integer(frame, 1, MAX_FILES)):
        yield from project_batch(directory, z, batch, pool, index_window)


class Result:
    """Never retain a result set in RAM. Optional bounded CSV spool for a caller."""

    def __init__(self, dest=None, limit=256 * MIB):
        self.h = sha256()
        self.bytes = self.rows = 0
        self.last = None
        self.dest = dest
        self.limit = integer(limit, 1)
        self.preview = b""

    def receive(self, proc):
        while raw := proc.read(65536):
            self.bytes += len(raw)
            check(self.bytes <= self.limit, "result byte budget")
            self.rows += raw.count(b"\n")
            self.h.update(raw)
            self.last = raw[-1]
            if len(self.preview) < 160:
                self.preview += raw[: 160 - len(self.preview)]
            if self.dest is not None:
                check(self.dest.write(raw) == len(raw), "short CSV write")
        check(self.last in (None, 10), "incomplete final CSV")
        if self.dest is not None:
            self.dest.flush()

    def summary(self):
        return dict(
            bytes=self.bytes,
            rows=self.rows,
            sha=self.h.hexdigest(),
            preview=self.preview.decode("ascii") if self.bytes <= 160 else None,
        )


class Reader(Process):
    def __init__(self, sql, groups, scratch):
        self.files = self.ack = 0
        self.cap = integer(groups, 1, 131072)
        self.scratch = integer(scratch, 0, (1 << 43) - 1)
        super().__init__(
            [GUEST + "/reader", "--sql", sql_text(sql), str(groups), str(scratch), "/tmp", "1"]
        )

    def submit(self, path):
        check(
            self.ack == self.files
            and path.startswith(GUEST + "/")
            and "\n" not in path
            and "\r" not in path,
            "unreleased slot",
        )
        self.send(path.encode() + b"\n")
        self.files += 1

    def immutable(self, paths):
        # A short list of *immutable, already verified* projections can
        # cross the VM boundary together. Consume every acknowledgement.
        check(0 < len(paths) <= MAX_FILES and self.files == self.ack, "immutable batch")
        check(
            all(
                p.startswith(GUEST + "/") and len(p) < 256 and "\n" not in p and "\r" not in p
                for p in paths
            ),
            "bad immutable path",
        )
        self.send(("\n".join(paths) + "\n").encode())
        block = self.exact(8 * len(paths), self.scan_failure)
        check(
            block == b"".join(pack("<Q", self.files + j + 1) for j in range(len(paths))),
            "bad batch release",
        )
        self.ack = self.files = self.files + len(paths)

    def scan_failure(self):
        return (
            f"SQL stopped after {self.ack} confirmed files. Check the Parquet inputs, "
            f"the {self.cap}-key budget and the {self.scratch} MiB spill limit."
        )

    def release(self):
        ordinal = unpack("<Q", self.exact(8, self.scan_failure))[0]
        check(ordinal == self.ack + 1, "bad slot acknowledgement")
        self.ack = ordinal

    def finish(self, result):
        check(self.ack == self.files and self.files, "unfinished handoff")
        self.send(f"!{self.files}\n".encode())
        self.end()
        result.receive(self)
        # A large merge can exhaust its allowance after every file was
        # acknowledged. Preserve the file count and budgets in that case.
        lines = self.complete(self.scan_failure())
        return reader_stats(lines, self.files, self.scratch, self.cap)


def reader_stats(lines, files, scratch, cap):
    check(len(lines) == 1, "unexpected diagnostic")
    fields = list(map(int, lines[0].split(b",")))
    check(
        len(fields) == 8
        and fields[0] == files
        and min(fields) >= 0
        and fields[3] <= scratch * MIB
        and fields[7] <= cap,
        "reader budget",
    )
    return dict(
        zip(
            ("consumed", "runs", "passes", "peak_scratch", "read", "written", "groups", "peak_keys"),
            fields,
        )
    )
