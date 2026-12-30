"""Test a logical petabyte at supported object sizes, with a small physical sample.

Every ordinal has a real, complete file behind it. The physical sample repeats.
Only the synthetic publisher and independent oracle know the placement rule.
"""

import argparse
import secrets
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from cases import Case
from model import inventory
from r2_pages import (
    ALIAS,
    DATA_CAP,
    GROUP_CAP,
    MIB,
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

FILES = 12_500_000
MATCHES = 64
GROUPS = 14
ROWS = 480_000
KEYS = 1024
STEP = 457
WIDTH = 8192
FAN = 32
NEAR, FAR, COMMON = 2, -3, 100
MASK = 1 << (GROUPS - 1)
ALL = (1 << GROUPS) - 1
CASES = {"near64": Case(NEAR, True), "far64": Case(FAR, True), "absent80": Case(0, False)}
BROAD = Case(COMMON, False)


def placement(n):
    near = list(range(MATCHES))
    far = [(i + 1) * n // MATCHES - 1 for i in range(MATCHES)]
    check(near[-1] < far[0] and far[-1] == n - 1, "overlapping test layout")
    return {FAR: far, NEAR: near}


def closed_form(case):
    raw = (
        b"0,NULL\n"
        if not case.group
        else b"".join(f"{i * STEP - ROWS // 2},{MATCHES}\n".encode() for i in range(KEYS))
    )
    return dict(
        sha=digest(raw),
        bytes=len(raw),
        rows=raw.count(b"\n"),
        preview=raw.decode() if len(raw) <= 160 else None,
    )


def make_file(folder, wire, key):
    import numpy as np
    import pyarrow as pa
    import pyarrow.parquet as pq

    path = folder / f"{key}.parquet"
    schema = pa.schema(
        [
            pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
            for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
        ]
    )
    cells = np.arange(ROWS, dtype=np.int32) - ROWS // 2

    def table(j):
        features = np.full(ROWS, COMMON, np.int32)
        if j == GROUPS - 1 and key != COMMON:
            features[: KEYS * STEP : STEP] = key
        return pa.table([cells, features, (cells + j) % 17 + 1], schema=schema)

    with pq.ParquetWriter(path, schema, compression=None, use_dictionary=False, store_schema=False) as out:
        for j in range(GROUPS):
            out.write_table(table(j))
    data = path.read_bytes()
    check(80_000_000 <= len(data) <= DATA_CAP, "sample file size")
    pf = pq.ParquetFile(path)
    check(pf.num_row_groups == GROUPS, "wrong groups per file")
    tail = data[-(8 + int.from_bytes(data[-8:-4], "little")) :]
    spans = bytearray()
    masks = {}
    for j in range(GROUPS):
        group = pf.read_row_group(j, use_threads=False)
        check(group.equals(table(j)), "wrong file contents")
        for feature in np.unique(group.column(1).to_numpy()):
            masks[int(feature)] = masks.get(int(feature), 0) | (1 << j)
        cols = [pf.metadata.row_group(j).column(k) for k in range(3)]
        lo = cols[0].data_page_offset
        hi = cols[-1].data_page_offset + cols[-1].total_compressed_size
        check(GROUP_CAP // 2 < hi - lo <= GROUP_CAP, "expected one range per group")
        spans.extend(SPAN.pack(lo, hi, ROWS, sha256(memoryview(data)[lo:hi]).digest()))
    check(masks == {COMMON: ALL, **({key: MASK} if key != COMMON else {})}, "membership audit")
    obj = wire.put(data, "data")
    check(obj.sha == digest(data) and obj.size == len(data), "wrong file acknowledgement")
    for lo in range(0, len(data), GROUP_CAP):
        hi = min(lo + GROUP_CAP, len(data))
        check(wire.span(obj, lo, hi, "data") == data[lo:hi], "file readback")
    return obj, tail, bytes(spans)


def full_reference(folder, n):
    """Read whole source files in DuckDB and scale each row by its multiplicity."""
    import duckdb
    from oracle import reference

    with duckdb.connect(config={"threads": 2, "memory_limit": "256MiB"}) as db:
        views = []
        for key, weight in ((COMMON, n - 2 * MATCHES), (FAR, MATCHES), (NEAR, MATCHES)):
            name = f"sample{len(views)}"
            db.from_parquet(str(folder / f"{key}.parquet")).create_view(name)
            views.append(f"SELECT *,{weight}::BIGINT AS copies FROM {name}")
        db.execute("CREATE VIEW sample AS " + " UNION ALL ".join(views))
        rows = db.execute("SELECT sum(copies) FROM sample").fetchone()[0]
        check(rows == n * GROUPS * ROWS, "row multiplicities")
        ref = dict(files=n, rows=rows, duckdb=duckdb.__version__, cases={})
        for name, c in CASES.items():
            sql = c.sql.replace("FROM t ", "FROM sample ").replace("COUNT(*)", "sum(copies)")
            if not c.group:
                sql = sql.replace("sum(copies)", "coalesce(sum(copies),0)").replace(
                    "SUM(value_count)", "sum(copies*value_count)"
                )
            answer = reference(db, sql)
            check(answer == closed_form(c), "independent sparse reference")
            ref["cases"][name] = dict(sql=c.sql, answer=answer)
        return ref


def audit(directory, files, pool, n):
    """Check the actual object links, every ordinal and all key masks after publication."""
    for j, (blob, tail, spans) in enumerate(files):
        check(
            directory.locate(j, template=True) == (blob, tail, list(SPAN.iter_unpack(spans))),
            "template mismatch",
        )

    def leaves(r, kind):
        if r[3]:
            for c in directory.children(r, kind):
                yield from leaves(c, kind)
        else:
            yield r

    def entries(name, kind, fmt):
        for batch in chunks(leaves(directory.root[name], kind), 6):
            pending = [directory.request(r[4], pool) for r in batch]
            for r, request in zip(batch, pending, strict=True):
                raw = directory.accept(request, retain=False)
                check(
                    len(raw) == fmt.size * r[2]
                    and fmt.unpack_from(raw)[0] == r[0]
                    and fmt.unpack_from(raw, len(raw) - fmt.size)[0] == r[1],
                    "leaf bounds",
                )
                yield from fmt.iter_unpack(raw)

    # Recompute scattered placement with a ceiling division at each
    # ordinal. A missing or duplicated hit must never pass on totals alone.
    sequence = 0
    broad = sha256()
    digests = {k: sha256() for k in (NEAR, FAR)}
    tokens = [bytes.fromhex(file[0].sha) for file in files]
    totals = [0, 0, 0]
    for i, slot, token in entries("inventory", "alias", ALIAS):
        j = ((i + 1) * MATCHES + n - 1) // n
        far = j * n < (i + 2) * MATCHES
        expected = 1 if i < MATCHES else 2 if far else 0
        check(i == sequence and slot == expected and token == alias_token(i, slot), "wrong logical file")
        totals[slot] += 1
        prefix = i.to_bytes(8, "little") + tokens[slot]
        broad.update(prefix + ALL.to_bytes(8, "little"))
        if slot:
            digests[NEAR if slot == 1 else FAR].update(prefix + MASK.to_bytes(8, "little"))
        sequence += 1
    check(sequence == n and totals == [n - 2 * MATCHES, MATCHES, MATCHES], "inventory coverage")
    posts = entries("hits", "post", POST)
    for k in (FAR, NEAR, COMMON):
        for j in range(n if k == COMMON else MATCHES):
            ordinal = (j + 1) * n // MATCHES - 1 if k == FAR else j
            check(next(posts, None) == (k, ordinal, ALL if k == COMMON else MASK), "wrong group posting")
    check(next(posts, None) is None, "unaccounted posting")
    checks = {name: digests[c.key].hexdigest() if c.group else digest(b"") for name, c in CASES.items()}
    return dict(plans=checks, dense_sha=broad.hexdigest())


def build(wire, folder, n):
    start = monotonic()
    targets = placement(n)
    layout = {i: k for k, positions in targets.items() for i in positions}
    keys = (COMMON, NEAR, FAR)
    with TemporaryDirectory(dir=folder) as tmp:
        files = [make_file(Path(tmp), wire, key) for key in keys]
        ref = full_reference(Path(tmp), n)
    print("checked physical templates and independent DuckDB answers", flush=True)
    sizes = [obj.size for obj, _, _ in files]
    size = (n - 2 * MATCHES) * sizes[0] + MATCHES * sum(sizes[1:])
    ranges = [[hi - lo for lo, hi, _, _ in SPAN.iter_unpack(desc)] for _, _, desc in files]
    data_total = (n - 2 * MATCHES) * sum(ranges[0]) + MATCHES * sum(map(sum, ranges[1:]))
    check(n != FILES or size >= 10**15, "logical sample below 1 PB")
    source = digest(encode([n, targets, [o.sha for o, _, _ in files]]))
    identity = dict(
        uuid="20423d07-0b4b-475a-a798-b3d9651a24ce", sequence=1, snapshot=str(n), field=2, manifest=source
    )
    meta = dict(files=n, groups=n * GROUPS, rows=ref["rows"], size=size, source=source, identity=identity)
    templates = build_tree(wire, "file", file_leaves(file_record(*rec) for rec in files))
    labels = (layout.get(i, COMMON) for i in range(n))
    postings = (
        (k, i, ALL if k == COMMON else MASK)
        for k in (FAR, NEAR, COMMON)
        for i in (range(n) if k == COMMON else targets[k])
    )
    with ThreadPoolExecutor(max_workers=6) as pool:
        tree = build_tree(
            wire, "alias", inventory(labels, dict(zip(keys, range(3))), WIDTH), FAN, pool=pool
        )
        print("inventory complete", n, round(monotonic() - start, 1), flush=True)
        hits = build_tree(wire, "post", posting_leaves(postings), FAN, pool=pool)
        pin = seal(wire, meta, tree, hits, aliases=templates)
        pin.update(mode=wire.mode)
        if wire.mode == "R2":
            pin["run"] = wire.w.run
        built = monotonic()
        print("checking both trees", round(built - start, 1), flush=True)
        directory = Directory(wire, pin, byte_limit=512 * MIB)
        ref.update(audit(directory, files, pool, n))
    out = dict(
        files=n,
        groups=meta["groups"],
        rows=meta["rows"],
        mode=wire.mode,
        logical_bytes=size,
        physical_files=len(files),
        physical_bytes=sum(sizes),
        sizes=sizes,
        group_bytes=ranges,
        dense_bytes=data_total,
        inventory_depth=tree[3],
        post_depth=hits[3],
        audit_index_gets=directory.gets,
        audit_index_bytes=directory.size,
        build_s=built - start,
        verify_s=monotonic() - built,
    )
    if wire.mode == "R2":
        out.update(publish=wire.w.stats(), http=dict(wire.metrics))
    write_ticket(folder / "reference.json", ref)
    write_ticket(folder / "source.json", out)
    write_ticket(folder / "pin", pin)
    print("verified", n, "files", size, "logical bytes", directory.size, "index bytes", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--smoke", action="store_true", help="use 8192 references")
    p.add_argument("--r2", action="store_true")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    count = 8192 if args.smoke else FILES
    if args.r2:
        run = secrets.token_hex(8)
        (args.out / "run").write_text(run)
        with binding(run, publish=True) as wire:
            build(wire, args.out, count)
    else:
        build(Local(args.out / "objects"), args.out, count)
