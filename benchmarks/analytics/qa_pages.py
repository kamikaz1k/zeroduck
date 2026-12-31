"""Post-study estimate, never used to choose a filter or serve a query.

Suppose an index can name the feature_id pages containing a key. Read those
pages and every projected page overlapping their row intervals, plus each
required dictionary. Count data transfers on the original file layout.
"""

import argparse
import gzip
import sys
from collections import Counter
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1]
for directory in ("remote_stream", "movielens"):
    sys.path.insert(0, str(BENCH / directory))

from qa_index import Catalog
from r2_pages import Local, check, digest, encode, integer

LOOKUPS = {"features": (87, 115), "cells": (1805, 16383)}
GAPS = (0, 65536)


def spans(chunk):
    start, end, pages = chunk
    first = 0
    for i, (size, count) in enumerate(pages):
        integer(size, 1)
        integer(count)
        if count:
            yield first, first + count, start, start + size
            first += count
        else:
            check(i == 0, "misplaced dictionary")
            yield None, None, start, start + size
        start += size
    check(start == end, "page size mismatch")


def ranges(chunks, hits, gap):
    """Merge adjacent fragments within one group, counting any gap bytes."""
    end = gets = size = 0
    for chunk in chunks:
        for first, last, a, b in spans(chunk):
            if first is None or any(first < y and x < last for x, y in hits):
                check(a >= end, "overlap")
                if end and a - end <= gap:
                    size += a - end
                else:
                    gets += 1
                size += b - a
                end = b
    return gets, size


def collect(folder, receipt):
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    source = receipt["source"]["census"]
    store = Local(folder / "index", folder / "data")
    catalog = Catalog(store, source["pin"])
    layout = []
    for ordinal in range(catalog.count):
        obj, _, groups = catalog.file(ordinal)
        raw = store.span(obj, 0, obj.size, "data")
        check(digest(raw) == obj.sha, "changed input")
        pf = pq.ParquetFile(pa.BufferReader(raw))
        table = []
        for j, (n, columns) in enumerate(groups):
            arrow = pf.read_row_group(
                j, columns=["feature_id"], use_threads=False
            ).column(0)
            check(len(arrow) == n and catalog.field == 2, "unexpected row group")
            # Store only offsets, lengths, page row counts and number of hits.
            chunks = [
                [
                    c[0],
                    c[1],
                    [[h + b, 0 if kind == 1 else r] for h, b, _, r, kind in c[-1]],
                ]
                for c in columns
            ]
            observations = {}
            for name, keys in LOOKUPS.items():
                wanted = pc.is_in(arrow, value_set=pa.array(keys, type=arrow.type))
                indices = pc.indices_nonzero(wanted).to_pylist()
                counts = [
                    sum(a <= i < b for i in indices)
                    for a, b, *_ in spans(chunks[1])
                    if a is not None
                ]
                check(sum(counts) == len(indices), "missing feature")
                observations[name] = counts
            table.append([n, chunks, observations])
        layout.append([obj.sha, table])
    return layout


def estimate(layout, receipt):
    meta = receipt["source"]["census"]["meta"]
    check(
        digest(b"".join(bytes.fromhex(h) for h, _ in layout)) == meta["source"],
        "wrong layout",
    )
    samples = {r["name"]: r for r in receipt["rows"] if r["name"] in LOOKUPS}
    matched = {k: Counter() for k in LOOKUPS}
    total = groups = 0
    for _, table in layout:
        for n, columns, counts in table:
            total += n
            groups += 1
            for c in columns:
                check(sum(p[1] for p in c[2]) == n, "unequal row counts")
            feature = [(a, b) for a, b, *_ in spans(columns[1]) if a is not None]
            for name, stats in matched.items():
                hits = [
                    (a, b)
                    for (a, b), count in zip(feature, counts[name], strict=True)
                    if integer(count, 0, b - a)
                ]
                if not hits:
                    continue
                chunks = [columns[i - 1] for i in samples[name]["columns"]]
                check(chunks == columns[-len(chunks) :], "unexpected projection")
                stats.update(
                    groups=1,
                    matches=sum(counts[name]),
                    feature_pages=len(hits),
                    feature_bytes=columns[1][1] - columns[1][0],
                    current=chunks[-1][1] - chunks[0][0],
                )
                for gap in GAPS:
                    gets, size = ranges(chunks, hits, gap)
                    stats.update({f"gets_{gap}": gets, f"bytes_{gap}": size})
    check(total == meta["rows"] and groups == meta["groups"], "wrong sample")
    for name, stats in matched.items():
        row = samples[name]
        check(
            stats["groups"] == row["data_gets"] == row["groups"]
            and stats["current"] == row["data_bytes"],
            "different baseline",
        )
    return {k: dict(v) for k, v in matched.items()}


if __name__ == "__main__":
    from qa_report import read

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "folder", type=Path, nargs="?", default=Path(".build/analytics/paired")
    )
    p.add_argument("--save", type=Path)
    args = p.parse_args()
    receipt = read()
    pages = collect(args.folder, receipt)
    print(encode(estimate(pages, receipt)).decode())
    if args.save:
        with args.save.open("xb") as fp:
            fp.write(gzip.compress(encode(pages), mtime=0))
