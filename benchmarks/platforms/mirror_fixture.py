"""Stream a new sparse S18 test fixture directly into the mirror.

Use the original independent file generator in memory. The only persisted
Parquet and index files are in the Linux volume. This is a physical query
fixture, not an Iceberg publication test.
"""

from hashlib import sha256
from pathlib import Path

from r2_pages import (
    SPAN,
    Blob,
    build_tree,
    check,
    digest,
    file_leaves,
    file_record,
    posting_leaves,
    read_ticket,
    seal,
)
from round_evidence import physical

SIZES = (4097, 40970, 409700)


class Fragmented:
    def __init__(self, n):
        check(n in SIZES, "unreviewed scale")
        receipt = read_ticket(
            Path(__file__).resolve().parents[1] / "results/platforms/rounds-files.json"
        )
        physical(receipt)
        self.n = n
        self.sql = receipt["sql"]
        self.reference = receipt["results"][str(n)]
        self.pin = None

    def __call__(self, emit):
        import pyarrow as pa
        import pyarrow.parquet as pq
        from writer_fixture import physical as parquet

        self.pin = None
        run = f"e{self.n:015x}"
        fingerprint = sha256()
        size = 0

        class Sink:
            def put(self, raw, kind="index"):
                h = digest(raw)
                emit((run, kind, h, len(raw)), raw)
                return Blob(h, len(raw), '"' + h[:32] + '"')

        sink = Sink()

        def files():
            nonlocal size
            for i in range(1, self.n + 1):
                raw = parquet(i)
                obj = sink.put(raw, "data")
                fingerprint.update(bytes.fromhex(obj.sha))
                size += obj.size
                footer = raw[-8 - int.from_bytes(raw[-8:-4], "little") :]
                pf = pq.ParquetFile(pa.BufferReader(raw))
                check(pf.num_row_groups == 1, "expected one group")
                group = pf.metadata.row_group(0)
                first, last = group.column(0), group.column(2)
                lo = first.dictionary_page_offset or first.data_page_offset
                hi = (
                    last.dictionary_page_offset or last.data_page_offset
                ) + last.total_compressed_size
                check(group.num_rows == 2 and 4 <= lo < hi <= len(raw) - len(footer), "bad span")
                span = SPAN.pack(lo, hi, 2, sha256(raw[lo:hi]).digest())
                yield file_record(obj, footer, span)

        # The physical fixture has one unique negative key and the key 7
        # in each file. Both postings cover the same single row group.
        def hits():
            for i in range(self.n, 0, -1):
                yield -i, i - 1, 1
            for i in range(self.n):
                yield 7, i, 1

        inventory = build_tree(sink, "file", file_leaves(files()))
        source = fingerprint.hexdigest()
        check(
            size == self.reference["size"] and source == self.reference["manifest"],
            "generated Parquet differs from the independent physical DuckDB check",
        )
        postings = build_tree(sink, "post", posting_leaves(hits()))
        identity = dict(
            uuid="651f9c98-ae21-4fcd-b404-132eacdbb35e",
            sequence=1,
            snapshot=str(self.n),
            field=2,
            manifest=source,
        )
        meta = dict(
            files=self.n,
            rows=self.n * 2,
            groups=self.n,
            source=source,
            identity=identity,
            size=size,
        )
        self.pin = dict(seal(sink, meta, inventory, postings), mode="emulator", run=run)


def verify_small():
    """Independent, RAM-only cross-check of the smallest generated directory."""
    import gzip
    import json

    from r2_pages import Directory, encode

    bodies = {}
    order = []

    class Memory:
        def span(self, obj, lo, hi, kind):
            return bodies[obj.sha][lo:hi]

    def emit(header, raw):
        _, kind, sha, size = header
        check(len(raw) == size and digest(raw) == sha, "bad in-memory object")
        bodies[sha] = raw
        if kind == "data":
            order.append(sha)

    fixture = Fragmented(4097)
    fixture(emit)
    directory = Directory(Memory(), fixture.pin)
    archive = Path(__file__).resolve().parents[1] / "results/platforms/mirror-generated.json.gz"
    with gzip.open(archive) as f:
        sample = json.load(f)
    check(sample["rows"][0]["settings"]["pins"] == [digest(encode(fixture.pin))], "changed pin")
    check(len(order) == len(set(order)) == 4097 and len(bodies) == 4167, "changed object count")
    for i, sha in enumerate(order):
        obj, tail, spans = directory.locate(i)
        body = bodies[obj.sha]
        check(obj.sha == sha and body.endswith(tail) and len(spans) == 1, "bad file mapping")
        lo, hi, rows, group_hash = spans[0]
        check(rows == 2 and sha256(body[lo:hi]).digest() == group_hash, "bad group mapping")

    def lookup(key):
        return list(
            directory.records("hits", lambda nodes: [r for r in nodes if r[0] <= key <= r[1]])
        )

    check(lookup(7) == [(i, 1) for i in range(4097)], "incomplete common key")
    for i in (1, 2, 63, 64, 65, 127, 128, 4095, 4096, 4097):
        check(lookup(-i) == [(i - 1, 1)], "wrong rare key")
    for key in (0, 6, 8, -4098, 2147483647, -2147483648):
        check(not lookup(key), "unexpected matching file")
    print("Verified 4,097 distinct files, range hashes, common and rare keys, and misses")


if __name__ == "__main__":
    verify_small()
