"""Validate changed files and move ZeroLang group postings into the writer's disk index."""

import os
from hashlib import sha256
from pathlib import Path
from struct import pack, unpack_from
from tempfile import NamedTemporaryFile

import dictionary
import pyarrow as pa
import pyarrow.parquet as pq
from ice_index import checked_build, first_page
from ice_pages import check_bytes, checked_fold
from ice_sql import mapped_groups
from r2_pages import (
    GROUP_CAP,
    SPAN,
    Blob,
    check,
    decode_files,
    digest,
    encode,
    file_record,
    hexword,
    integer,
    signed_mask,
)
from remote_data import Part
from sharded import Sharded

BATCH = 30
MAX_PAIRS = 262144


def fingerprint(d):
    return digest(encode([d.path, d.size, d.rows, d.offsets]))


def sha_name(path):
    return hexword(path.rsplit("/", 1)[-1].removesuffix(".parquet"))


class Lake(Sharded):
    """A read-only digest-named Parquet directory plus a separate writable index."""

    def __init__(self, folder, data, *, flat=False):
        super().__init__(folder, Path(data).resolve())
        self.flat = flat

    def location(self, h):
        return self.data / h if self.flat else self.data / h[:2] / (h + ".parquet")

    def put(self, raw, kind="index"):
        check(kind == "index", "publisher cannot write data files")
        h = digest(raw)
        dst = self.folder / h
        if not dst.exists():
            # A killed writer may leave an unreferenced staging inode.
            # An incomplete page must never occupy its permanent address.
            with NamedTemporaryFile(dir=self.folder) as f:
                check(f.write(raw) == len(raw), "short page write")
                f.flush()
                os.fsync(f.fileno())
                try:
                    os.link(f.name, dst)
                except FileExistsError:
                    pass
                else:
                    return Blob(h, len(raw), '"' + h[:32] + '"')
        check(
            dst.stat().st_size == len(raw) and dst.read_bytes() == raw,
            "immutable page differs",
        )
        return Blob(h, len(raw), '"' + h[:32] + '"')

    def sync(self):
        fd = os.open(self.folder, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)

    def admit(self, d):
        h = sha_name(d.path)
        check(d.path == self.location(h).as_uri(), "unregistered data location")
        return h

    def identify(self, d):
        h = self.admit(d)
        return Blob(h, d.size, '"' + h[:32] + '"')


class Source:
    """Read each byte once. Fetch the last window first to locate the footer."""

    def __init__(self, lake, d, counters):
        self.obj = obj = lake.identify(d)
        check(
            obj.size == d.size and obj.sha == sha_name(d.path),
            "unexpected object identity",
        )
        self.lake, self.c = lake, counters
        self.sha = sha256()
        self.at = self.start = 0
        self.last = max(0, obj.size - GROUP_CAP)
        tail = self.get(self.last, obj.size)
        check(tail[-4:] == b"PAR1", "bad Parquet trailer")
        n = integer(
            8 + int.from_bytes(tail[-8:-4], "little"), 9, min(65535, obj.size - 4)
        )
        self.tail = tail[-n:]
        self.window = tail if self.last == 0 else b""
        self.reserve = tail
        check(self.through(4) == b"PAR1", "bad Parquet header")

    def get(self, lo, hi):
        raw = self.lake.span(self.obj, lo, hi, "data")
        self.c["data_reads"] += 1
        self.c["data_bytes"] += len(raw)
        check(len(raw) == hi - lo, "truncated Parquet")
        return raw

    def through(self, stop):
        """Advance in order. Bound returned slices and discarded gaps."""
        integer(stop, self.at, min(self.at + GROUP_CAP, self.obj.size))
        a = self.at
        while a < stop:
            if a == self.start + len(self.window):
                self.start = a
                self.window = (
                    self.reserve
                    if a == self.last
                    else self.get(a, min(self.last, a + GROUP_CAP))
                )
            b = min(self.start + len(self.window), stop)
            check(a < b, "stalled Parquet input")
            part = memoryview(self.window)[a - self.start : b - self.start]
            self.sha.update(part)
            if a == self.at:
                buf = part
            else:
                buf = bytes(buf) + part
            a = b
        if self.at == stop:
            return b""
        self.at = stop
        return buf

    def skip(self, stop):
        while self.at < stop:
            self.through(min(stop, self.at + GROUP_CAP))


def describe(source, d):
    obj = source.obj
    tail = source.tail
    metadata = pq.read_metadata(pa.BufferReader(b"PAR1" + tail))
    check(
        metadata.num_row_groups == len(d.offsets)
        and metadata.num_columns == 3
        and metadata.num_rows == d.rows,
        "incorrect file totals",
    )
    lengths = []
    groups = []
    parts = []
    stop = 4
    for j, expected in enumerate(d.offsets):
        group = metadata.row_group(j)
        cols = [group.column(k) for k in range(3)]
        lo, a, b = map(first_page, cols)
        hi = b + cols[2].total_compressed_size
        check(
            stop <= lo == expected < a < b < hi <= obj.size - len(tail)
            and hi - lo <= GROUP_CAP,
            "wrong group offsets",
        )
        check(
            all(
                c.physical_type == "INT32"
                and c.compression == "SNAPPY"
                and first_page(c) + c.total_compressed_size == end
                for c, end in zip(cols, (a, b, hi), strict=True)
            ),
            "unsupported column extent",
        )
        lengths.append(integer(group.num_rows, 1, 1 << 24))
        groups.append((lo, hi, group.num_rows))
        parts.append(Part(0, a, b, b""))
        stop = hi
    # Recognize both the field-ID and table-name-mapping footer variants.
    mapped_groups(tail, lengths)
    ranges = dictionary.spans(tail, parts, obj.size, partial=True)
    check(
        ranges is not None and len(ranges) == len(d.offsets),
        "unsupported feature layout",
    )
    spans = bytearray()
    pages = []
    for (lo, hi, rows), span in zip(groups, ranges, strict=True):
        source.skip(lo)
        raw = source.through(hi)
        spans.extend(SPAN.pack(lo, hi, rows, sha256(raw).digest()))
        if span is None:
            pages.append(None)
        else:
            a, b = span
            check(lo <= a < b <= hi and b - a <= GROUP_CAP, "dictionary extent")
            count, page = dictionary.page(memoryview(raw)[a - lo : b - lo])
            integer(len(page), 1, 1 << 20)
            # Detach only compressed dictionaries. No native ingestion
            # until the whole object and all extents have been checked.
            pages.append((count, bytes(page)))
    source.skip(obj.size)
    check(source.sha.hexdigest() == obj.sha, "changed Parquet content")
    data = file_record(obj, tail, spans)
    decode_files(data, 1)
    return data, pages


class Extract:
    """The native ingester and fold execute on bounded frames across file boundaries."""

    def __init__(self, db, lake, builder, folder, counters):
        self.db, self.lake, self.builder, self.folder, self.c = (
            db,
            lake,
            builder,
            folder,
            counters,
        )
        self.batch = []
        self.body = bytearray()
        self.pairs = 0

    def file(self, slot, d):
        source = Source(self.lake, d, self.c)
        obj = source.obj
        data, ranges = describe(source, d)
        del source
        self.db.execute(
            "INSERT INTO files VALUES(?,?,?,?,?,?,?,?)",
            (slot, d.path, obj.sha, d.size, d.rows, len(ranges), fingerprint(d), data),
        )
        self.c["opened"] += 1
        self.c["new_groups"] += len(ranges)
        must = 0
        for j, span in enumerate(ranges):
            if span is None:
                must |= 1 << j
                continue
            count, page = span
            integer(len(page), 1, 1 << 20)
            if (
                len(self.batch) == BATCH
                or self.pairs + count > MAX_PAIRS
                or len(self.body) + 8 + len(page) > 4 << 20
            ):
                self.flush()
            self.batch.append((slot, j))
            self.body.extend(pack("<II", count, len(page)))
            self.body.extend(page)
            self.pairs += count
        if must:
            self.c["fallback"] += must.bit_count()
            self.db.execute("INSERT INTO must VALUES(?,?)", (slot, signed_mask(must)))

    def flush(self):
        if not self.batch:
            return
        n = len(self.batch)
        self.c["native_batches"] += 1
        self.c["peak_batch"] = max(n, self.c["peak_batch"])
        keys = checked_build(self.builder, n, self.body)
        block = checked_fold(self.folder, n, keys)
        groups, width, values = check_bytes(block, len(block))
        check(groups == n and width == 8, "unexpected native batch")
        positions = self.batch

        def rows():
            for i, k in enumerate(values):
                bits = unpack_from("<I", block, 20 + i * 8)[0]
                # Convert absolute stripe positions back to the file's
                # row-group numbers. Several batches may touch one file.
                while bits:
                    bit = (bits & -bits).bit_length() - 1
                    slot, j = positions[bit]
                    mask = 0
                    while bits:
                        bit = (bits & -bits).bit_length() - 1
                        other, j = positions[bit]
                        if other != slot:
                            break
                        mask |= 1 << j
                        bits &= bits - 1
                    yield int(k), slot, signed_mask(mask)

        self.db.executemany(
            """INSERT INTO posts VALUES(?,?,?)
            ON CONFLICT(k,id) DO UPDATE SET mask=mask|excluded.mask""",
            rows(),
        )
        self.c["dictionary_groups"] += n
        self.batch.clear()
        self.body.clear()
        self.pairs = 0
