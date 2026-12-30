"""Complete synthetic inventory, with physical template files small enough
to execute every hit. Logical aliases contribute with multiplicity. No
missing object or lookup indicates a synthetic negative answer.
"""

import argparse
import hashlib
import tempfile
from collections import Counter
from pathlib import Path
from time import monotonic

from cases import Case
from r2_pages import (
    ALIAS,
    POST,
    SPAN,
    Directory,
    Local,
    alias_token,
    build_tree,
    check,
    chunks,
    digest,
    encode,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
    write_ticket,
)
from r2_stream_store import binding

N_PB = 1_953_125
N_QUAD = 7_812_500
DENSE = 100
# A signed key at either end also exercises signed page boundaries.
CASES = {
    "missing": Case(0, False),
    "one": Case(-(1 << 31), False),
    "scatter512": Case(-5, True),
    "scatter2048": Case(-3, True),
    "local2048": Case(2, True),
    "long": Case(13, True, 10),
    "dense": Case(DENSE, False),
    "dense-groups": Case(DENSE, True),
    "last": Case((1 << 31) - 1, False),
}
FEATURES = list(dict.fromkeys(c.key for c in CASES.values() if c.key))
DISTINCT = 5
NAME = "logical-reuse-v1"


def locations(n, k):
    if k == FEATURES[0]:
        return (0,)
    if k == FEATURES[-1]:
        return (n - 1,)
    if k in (-5, -3):
        m = min(512 if k == -5 else 2048, n)
        return ((i * n) // m for i in range(m))
    if k == 2:
        return range(min(n, 2048))
    if k == 13:
        return range(min(n, 65537))
    if k == DENSE:
        return range(n)
    raise ValueError("unknown generator key")


def flags_at(n):
    """Only exceptional template identities need a set. Never an N-entry array."""

    def flag(key):
        return 1 << FEATURES.index(key)

    exceptions = Counter()
    for key in (FEATURES[0], -5, -3, FEATURES[-1]):
        for pos in locations(n, key):
            exceptions[pos] |= flag(key)
    dense = flag(DENSE)
    clustered = flag(2)
    long = flag(13)
    for i in range(n):
        v = dense | exceptions.get(i, 0)
        if i < 2048:
            v |= clustered
        if i < 65537:
            v |= long
        yield v * DISTINCT + i % DISTINCT


def rows_for(label):
    bits, j = divmod(label, DISTINCT)
    # Each template has four real row groups. Include a second occurrence
    # of a key in another group and tied negative group values.
    rows = [[(j - 2, DENSE, 3)] for _ in range(4)]
    for bit, key in enumerate(FEATURES):
        if bits & (1 << bit) and key != DENSE:
            rows[bit % 4].append((j * 10 + bit - 10, key, bit + 1))
            if key in (-5, -3, 2, 13):
                rows[(bit + 1) % 4].append((j - 2, key, 1))
    return rows


def template(label):
    import pyarrow as pa
    import pyarrow.parquet as pq

    schema = pa.schema(
        [
            pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
            for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
        ]
    )
    writer = pa.BufferOutputStream()
    with pq.ParquetWriter(
        writer,
        schema,
        compression="snappy",
        use_dictionary=False,
        store_schema=False,
        data_page_version="1.0",
    ) as out:
        for rows in rows_for(label):
            out.write_table(pa.table(list(map(list, zip(*rows))), schema=schema))
    body = writer.getvalue().to_pybytes()
    f = pq.ParquetFile(pa.BufferReader(body))
    tail = body[-(8 + int.from_bytes(body[-8:-4], "little")) :]
    masks = Counter()
    extents = bytearray()
    for j in range(f.num_row_groups):
        g = f.metadata.row_group(j)
        a = g.column(0).data_page_offset
        b = g.column(2).data_page_offset + g.column(2).total_compressed_size
        extents.extend(SPAN.pack(a, b, g.num_rows, hashlib.sha256(body[a:b]).digest()))
        for k in f.read_row_group(j).column(1).to_pylist():
            masks[k] |= 1 << j
    check(len(extents) == 4 * SPAN.size, "wrong template count")
    return body, tail, extents, masks, f.metadata.num_rows


def inventory(labels, ids, width):
    low = 0
    for page in chunks(labels, width):
        raw = bytearray()
        for i, label in enumerate(page, low):
            index = ids[label]
            raw.extend(ALIAS.pack(i, index, alias_token(i, index)))
        yield low, low + len(page) - 1, len(page), raw
        low += len(page)


def postings(n, masks):
    # Independent verification against every real template slot is below.
    # Masks here depend only on the key. A different placement can never
    # remove another occurrence of the same key within the file.
    for k in FEATURES:
        (only,) = {value[k] for value in masks.values() if k in value}
        for i in locations(n, k):
            yield k, i, only


def reference(hist, folder, n):
    """Independent DuckDB reference over the complete compressed repetition
    model. A SQL GROUP BY adds each template's multiplicity exactly once.
    No streaming directory or posting information enters the reference.
    """
    import duckdb
    from oracle import reference

    with duckdb.connect(config={"threads": 1}) as db:
        db.execute(
            "CREATE TABLE sample(cell_id INTEGER,feature_id INTEGER,value_count INTEGER,copies BIGINT)"
        )
        for label, weight in hist.items():
            db.execute(
                "INSERT INTO sample SELECT *,? FROM read_parquet(?)",
                [weight, str(folder / f"{label}.parquet")],
            )
        out = dict(
            files=n,
            duckdb=duckdb.__version__,
            rows=db.execute("SELECT sum(copies) FROM sample").fetchone()[0],
            cases={},
        )
        for name, c in CASES.items():
            if c.group:
                sql = (
                    "SELECT cell_id,sum(copies) FROM sample WHERE feature_id="
                    + str(c.key)
                    + " GROUP BY 1 ORDER BY 2 DESC,1"
                )
                if c.limit:
                    sql += " LIMIT " + str(c.limit)
            else:
                sql = (
                    "SELECT coalesce(sum(copies),0),sum(copies*value_count) FROM sample WHERE feature_id="
                    + str(c.key)
                )
            out["cases"][name] = dict(sql=c.sql, answer=reference(db, sql))
        return out


def verify(d, hist, ids, masks, n):
    # Enumerate every inventory leaf and require every observed key-group
    # membership exactly once. Positive ordered hits plus equal counts prove
    # coverage for this generated model. This audit has publisher scope.
    stats = Counter()

    def leaves(r, kind):
        if r[3]:
            for ch in d.children(r, kind):
                yield from leaves(ch, kind)
        else:
            yield d.page(r[4])

    labels = list(sorted(ids))
    expected_labels = iter(flags_at(n))
    total = 0
    for body in leaves(d.root["inventory"], "alias"):
        for i, slot, h in ALIAS.iter_unpack(body):
            check(
                i == total and slot == ids[next(expected_labels)] and h == alias_token(i, slot),
                "wrong file lookup",
            )
            total += 1
    check(total == n and next(expected_labels, None) is None, "incomplete logical inventory")
    for i in range(len(labels)):
        d.locate(i, template=True)

    # Reconstruct placement independently from interval arithmetic. This
    # catches swapped ordinals even if total hit counts are unchanged.
    def observed(i):
        active = 1 << FEATURES.index(DENSE)
        if i == 0:
            active |= 1
        if i == n - 1:
            active |= 1 << (len(FEATURES) - 1)
        if i < 2048:
            active |= 1 << FEATURES.index(2)
        if i < 65537:
            active |= 1 << FEATURES.index(13)
        for key, step in ((-5, min(512, n)), (-3, min(2048, n))):
            j = (step * i + n - 1) // n
            if j * n < (i + 1) * step:
                active |= 1 << FEATURES.index(key)
        return active * DISTINCT + i % DISTINCT

    prev = None
    for body in leaves(d.root["hits"], "post"):
        for k, i, mask in POST.iter_unpack(body):
            check(prev is None or prev < (k, i), "overlap")
            check(i < n and mask > 0 and mask == masks[observed(i)].get(k, 0), "wrong post")
            stats[k] += 1
            prev = (k, i)
    want = Counter()
    for label, weight in hist.items():
        for k in masks[label]:
            want[k] += weight
    check(want == stats, "lost or extra membership")
    return dict(stats)


def generate(sink, folder, n, width, fan):
    start = monotonic()
    hist = Counter(flags_at(n))
    ids = {label: i for i, label in enumerate(sorted(hist))}
    records = []
    masks = {}
    sizes = {}
    rows = 0
    with tempfile.TemporaryDirectory(dir=folder) as name:
        local = Path(name)
        for label in ids:
            raw, tail, spans, m, count = template(label)
            (local / f"{label}.parquet").write_bytes(raw)
            blob = sink.put(raw, "data")
            check(digest(sink.span(blob, 0, blob.size, "data")) == digest(raw), "wrong template bytes")
            masks[label] = m
            sizes[label] = len(raw)
            records.append(file_record(blob, tail, spans))
            rows += count * hist[label]
        oracle = reference(hist, local, n)
        check(oracle["rows"] == rows, "wrong logical row count")
    meta = dict(
        files=n,
        groups=n * 4,
        rows=rows,
        size=sum(sizes[label] * copies for label, copies in hist.items()),
        source=digest(encode([NAME, n, sorted(hist.items())])),
        identity=dict(
            uuid="5141834d-19fa-4913-9778-1c3a959d57f1",
            sequence=1,
            snapshot=str(n),
            field=2,
            manifest=digest(encode([NAME, n])),
        ),
    )
    templates = build_tree(sink, "file", file_leaves(records), fan)
    print("wrote", len(records), "templates", sum(sizes.values()), "bytes", flush=True)
    files = build_tree(sink, "alias", inventory(flags_at(n), ids, width), fan)
    print("inventory complete", n, round(monotonic() - start, 2), flush=True)
    posts = build_tree(sink, "post", posting_leaves(postings(n, masks)), fan)
    ticket = seal(sink, meta, files, posts, aliases=templates)
    ticket.update(mode=sink.mode)
    if sink.mode == "R2":
        ticket["run"] = sink.w.run
    built = monotonic()
    print("index built", round(built - start, 2), "seconds", flush=True)
    d = Directory(sink, ticket, byte_limit=1 << 32, get_limit=1 << 18)
    calls = verify(d, hist, ids, masks, n)
    totals = dict(
        files=n,
        groups=n * 4,
        rows=rows,
        logical_bytes=meta["size"],
        physical_files=len(ids),
        physical_bytes=sum(sizes.values()),
        page_files=width,
        fanout=fan,
        inventory_depth=files[3],
        post_depth=posts[3],
        posts=calls,
        mode=sink.mode,
        build_s=built - start,
        verify_s=monotonic() - built,
        audit_index_gets=d.gets,
        audit_index_bytes=d.size,
    )
    if sink.mode == "R2":
        totals["publish"] = sink.w.stats()
    write_ticket(folder / "reference.json", oracle)
    write_ticket(folder / "model.json", totals)
    write_ticket(folder / "pin", ticket)
    print("verified", totals, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--files", type=int, choices=[128, 8192, 65537, N_PB, N_QUAD], default=8192)
    p.add_argument("--width", type=int, default=2048, choices=[64, 128, 512, 2048, 8192])
    p.add_argument("--fan", type=int, default=128, choices=[4, 8, 32, 128])
    p.add_argument("--r2", action="store_true")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    if a.r2:
        import secrets

        run = secrets.token_hex(8)
        (a.out / "run").write_text(run)
        with binding(run, publish=True) as remote:
            generate(remote, a.out, a.files, a.width, a.fan)
    else:
        generate(Local(a.out / "objects"), a.out, a.files, a.width, a.fan)
