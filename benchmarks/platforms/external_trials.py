"""Disk trial on the local HTTPS mirror. Each case uses a whole SQL answer."""

import argparse
import gzip
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from direct_lab import check_host, deployment, host_sample
from external_matrix import DISK, KEY, RESULT, SIZES, SUITES, WIDTH
from fleet import disk
from oracle import reference
from r2_pages import (
    Directory,
    Local,
    SPAN,
    build_tree,
    check,
    digest,
    encode,
    file_leaves,
    file_record,
    posting_leaves,
    read_ticket,
    seal,
    write_ticket,
)
from round_trials import setup, command
from writer_trials import ROOT

BASE = ROOT / "external"
FOLDER = Path(".build/owner")


def make():
    """260k fresh signed keys per file plus a repeated key, a NULL and a miss."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    disk()
    FOLDER.mkdir(parents=True, exist_ok=True)
    store = Local(BASE / "pages")
    data = BASE / "data"
    data.mkdir(exist_ok=True)
    schema = pa.schema(
        [
            pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
            for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
        ]
    )
    entries = []
    for i in range(max(SIZES)):
        lo = (i - max(SIZES) // 2) * WIDTH
        table = pa.table(
            [
                [*range(lo, lo + WIDTH), -(2**31), None, 2**31 - 1],
                [KEY] * (WIDTH + 2) + [0],
                [i] * (WIDTH + 3),
            ],
            schema=schema,
        )
        out = pa.BufferOutputStream()
        pq.write_table(
            table,
            out,
            compression="snappy",
            use_dictionary=["feature_id", "value_count"],
            store_schema=False,
            data_page_version="1.0",
        )
        raw = out.getvalue().to_pybytes()
        h = digest(raw)
        path = data / h[:2] / (h + ".parquet")
        path.parent.mkdir(exist_ok=True)
        if not path.exists():
            with path.open("xb") as f:
                check(f.write(raw) == len(raw), "short fixture")
        check(path.read_bytes() == raw, "fixture changed")
        from r2_pages import Blob

        obj = Blob(h, len(raw), '"' + h[:32] + '"')
        pf = pq.ParquetFile(pa.BufferReader(raw))
        check(
            pf.num_row_groups == 1 and pf.read_row_group(0, use_threads=False).equals(table),
            "fixture round trip",
        )
        tail = raw[-(8 + int.from_bytes(raw[-8:-4], "little")) :]
        cols = [pf.metadata.row_group(0).column(j) for j in range(3)]
        offsets = [c.dictionary_page_offset or c.data_page_offset for c in cols]
        a, b = offsets[0], offsets[-1] + cols[-1].total_compressed_size
        span = SPAN.pack(a, b, table.num_rows, sha256(raw[a:b]).digest())
        entries.append((obj, tail, span))
        n = i + 1
        if n not in SIZES:
            continue
        manifest = sha256()
        for j, (o, _, _) in enumerate(entries):
            manifest.update(
                j.to_bytes(8, "little") + bytes.fromhex(o.sha) + (1).to_bytes(8, "little")
            )
        source = manifest.hexdigest()
        identity = dict(
            uuid="0f9ed2cb-f1b0-4a2c-acda-08af0dca456e",
            sequence=1,
            snapshot=str(n),
            field=2,
            manifest=digest(source.encode()),
        )
        meta = dict(
            files=n,
            rows=n * (WIDTH + 3),
            groups=n,
            source=source,
            identity=identity,
            size=sum(o.size for o, _, _ in entries),
        )
        tree = build_tree(store, "file", file_leaves(file_record(*r) for r in entries))
        posts = build_tree(
            store, "post", posting_leaves((k, j, 1) for k in (0, KEY) for j in range(n))
        )
        ticket = seal(store, meta, tree, posts)
        ticket.update(mode="emulator", run=f"d{n:015x}")
        directory = Directory(store, ticket)
        for j, (o, t, s) in enumerate(entries):
            check(directory.locate(j) == (o, t, list(SPAN.iter_unpack(s))), "bad file descriptor")
        summary = dict(
            pin=ticket,
            files=n,
            rows=meta["rows"],
            size=meta["size"],
            manifest=source,
            source="files",
            items=[r[0].sha for r in entries],
        )
        entry = BASE / f"snapshot-{n}"
        if entry.exists():
            check(read_ticket(entry) == summary, "existing fixture differs")
        else:
            write_ticket(entry, summary)
        print(n, meta["rows"], "rows", meta["size"], "bytes")


def inputs(cases):
    names = {s for c in cases.values() for s in c.sources}
    routes, pins, paths, identity = (
        setup({"cells-45"}, "mirror") if "cells-45" in names else ({}, {}, {}, {})
    )
    if "cells-45" in names:
        identity["cells-45"]["rows"] = 1347714137
    for name in names - {"cells-45"}:
        d = read_ticket(BASE / ("snapshot-" + name))
        pin = pins[name] = d.pop("pin")
        routes[pin["run"]] = (BASE / "pages", BASE / "data")
        paths[name] = [BASE / "data" / h[:2] / (h + ".parquet") for h in d.pop("items")]
        identity[name] = d
        check(all(digest(p.read_bytes()) == p.stem for p in paths[name]), "changed originals")
    return routes, pins, paths, identity


def refs(suite):
    disk()
    FOLDER.mkdir(parents=True, exist_ok=True)
    check(duckdb.__version__ == "2.0.1", "reference version")
    cases = SUITES[suite]
    _, pins, paths, identity = inputs(cases)
    cache = {}
    answers = {}
    with (
        TemporaryDirectory(dir=FOLDER) as tmp,
        duckdb.connect(
            config={
                "threads": 2,
                "memory_limit": "1GiB",
                "temp_directory": tmp,
                "max_temp_directory_size": "2GiB",
            }
        ) as db,
    ):
        for src, data in paths.items():
            db.read_parquet([str(p) for p in data]).create_view(src)
            ((n,),) = db.execute(f'SELECT count(*) FROM "{src}"').fetchall()
            check(n == identity[src]["rows"], "wrong row count")
        for name, c in cases.items():
            signature = (c.sources, c.query.sql)
            if signature not in cache:
                for table, src in zip(("t", "u"), c.sources):
                    db.execute(f'CREATE OR REPLACE TEMP VIEW {table} AS SELECT * FROM "{src}"')
                cache[signature] = reference(db, c.query.sql)
            answers[name] = cache[signature]
            print(name, answers[name]["rows"], "reference rows", answers[name]["sha"][:14])
    return dict(
        version=duckdb.__version__,
        sources=identity,
        pins={k: digest(encode(p)) for k, p in pins.items()},
        answers=answers,
    )


def collect(suite, dest, *, guard_host=False, cooldown=0):
    check(not cooldown or guard_host, "cooldown needs --guard-host")
    disk()
    if guard_host:
        check_host()
    cases = SUITES[suite]
    check(not dest.exists() and not dest.with_suffix(".partial").exists(), "new output required")
    routes, pins, _, sources = inputs(cases)
    oracle = read_ticket(FOLDER / (suite + ".reference"))
    check(
        oracle["sources"] == sources
        and oracle["pins"] == {k: digest(encode(p)) for k, p in pins.items()},
        "wrong snapshot",
    )
    check(set(oracle["answers"]) == set(cases), "missing SQL reference")
    rows = []
    if guard_host:
        check_host()
    with deployment("mirror", ice=routes, pins=tuple(pins.values()),
                    measure_interfaces=True, spill=DISK) as (call, state):
        for rep in range(max(c.repeats for c in cases.values())):
            for step, (name, c) in enumerate(cases.items()):
                if rep >= c.repeats:
                    continue
                for e in ("zero", "duckdb") if (rep + step) % 2 == 0 else ("duckdb", "zero"):
                    if guard_host:
                        paused = check_host(cooldown=cooldown if rows else 0)
                        if cooldown:
                            state.setdefault("pause_seconds", []).append(paused)
                    cmd = command(c, e, pins)
                    cmd["consume"] = True
                    if not name.endswith("-default"):
                        cmd["spec"]["peer_disk_mib"] = DISK
                        cmd["spec"]["options"]["result_mib"] = RESULT
                    print("begin", name, e, rep, flush=True)
                    host = host_sample()
                    r = call(cmd, timeout=660)
                    check(r["answer"] == oracle["answers"][name], "result mismatch")
                    check(r["engine"] == e and r["stats"]["consumed"] == r["tasks"], "coverage")
                    check(
                        r["handoff"] == "direct"
                        and not r["scan"]
                        and all(not v["put"] and not v["tx"] for v in r["traffic"].values()),
                        "unexpected writes",
                    )
                    x = r["exchange"]
                    spec = cmd["spec"]
                    settings = dict(
                        pool=spec["pool"],
                        options=spec["options"],
                        timeout=spec["peer_timeout_s"],
                        window=spec["stage_tasks"],
                        codec=spec["codec"],
                        compact=spec["compact_control"],
                        reuse=spec.get("batch_ranges", True),
                        merge_all=spec.get("merge_all", False),
                        disk=spec.get("peer_disk_mib", 0),
                        replay=spec.get("peer_replay", False),
                        query=digest(spec["sql"].encode()),
                        pins=[digest(encode(pins[src])) for src in c.sources],
                    )
                    r.update(name=name, rep=rep, host=host, settings=settings)
                    rows.append(r)
                    print(
                        "ok",
                        name,
                        e,
                        rep,
                        r["tasks"],
                        "tasks",
                        x.get("folds", 0),
                        "merges",
                        round(r["ns"] / 1e6, 2),
                        "ms",
                        x.get("peak_retained", 0),
                        "bytes retained",
                        r["answer"]["bytes"],
                        "answer bytes",
                        flush=True,
                    )
                    with dest.with_suffix(".partial").open("ab") as f:
                        f.write(encode(r) + b"\n")
    with dest.open("xb") as f:
        f.write(
            gzip.compress(
                encode(dict(suite=suite, oracle=oracle, nodes=state, rows=rows)), mtime=0
            )
        )
    print("verified", len(rows), state["peak_kib"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", choices=["make", *SUITES])
    parser.add_argument("out", nargs="?", type=Path)
    parser.add_argument(
        "--guard-host",
        action="store_true",
        help="Stop before a new timed query on high load or Mac memory pressure",
    )
    parser.add_argument(
        "--cooldown-s",
        type=int,
        default=0,
        metavar="SECONDS",
        help="With --guard-host, rest for 1–60 seconds between queries. Allow another minute for warnings to clear.",
    )
    args = parser.parse_args()
    check(0 <= args.cooldown_s <= 60, "cooldown out of range")
    if args.suite == "make":
        make()
    elif not args.out:
        write_ticket(FOLDER / (args.suite + ".reference"), refs(args.suite))
    else:
        collect(args.suite, args.out, guard_host=args.guard_host, cooldown=args.cooldown_s)
