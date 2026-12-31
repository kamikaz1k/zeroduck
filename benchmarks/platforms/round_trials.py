"""Indexed, signed HTTPS on one fixed ARM64 pool. Never opens an AWS account."""

import argparse
import gzip
import sqlite3
from contextlib import closing
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

import duckdb
from direct_lab import deployment, host_sample
from oracle import reference
from query_job import definition
from r2_pages import check, digest, encode, read_ticket
from relation_trials import SKEW, originals
from round_matrix import ENGINES, METERED, OPTIONS, SUITES, TIMEOUT
from writer_trials import ROOT, scenarios


def setup(names, target):
    inventory = ROOT / "inventory"
    catalog = (inventory / "expected.sqlite").resolve().as_uri() + "?mode=ro"
    paths, identity = {}, {}
    scales = {int(n): ROOT / ("pub" + n) for n in names if n.isdecimal()}
    routes, cases = scenarios(scales, None)
    pins = {str(n): cases[f"{n}/before"][0] for n in scales}
    for src in sorted(names):
        h = sha256()
        if src.isdecimal():
            total = int(src)
            with closing(sqlite3.connect(catalog, uri=True)) as db:
                stmt = "select i,h,size from source where i <= ? order by i"
                n = size = 0
                for i, sha, length in db.execute(stmt, (total,)):
                    n += 1
                    check(n == i, "file sequence")
                    size += length
                    h.update(bytes.fromhex(sha))
                    if total <= 4097:
                        paths.setdefault(src, []).append(
                            inventory / "data" / sha[:2] / (sha + ".parquet")
                        )
                check(n == total, "file count")
            identity[src] = dict(
                files=total,
                size=size,
                manifest=h.hexdigest(),
                rows=2 * total,
                source="files" if src in paths else "generated",
            )
        else:
            if src == "skew":
                run = "c000000000000001"
                routes[run] = (SKEW / "pages", SKEW / "data")
                pins[src] = dict(read_ticket(SKEW / "pin"), mode="emulator", run=run)
            elif src == "cells-45":
                r, loaded = scenarios({}, ROOT / "real3")
                routes.update(r)
                pins[src] = loaded[src + "/selective"][0]
            else:
                from fixtures_lab import inputs

                pins[src] = inputs(src)[0]
            data = originals("cells" if src == "cells-45" else src)
            for path in data:
                h.update(bytes.fromhex(path.name.removesuffix(".parquet")))
            paths[src] = data
            identity[src] = dict(
                files=len(data),
                size=sum(p.stat().st_size for p in data),
                manifest=h.hexdigest(),
                source="files",
            )
    check(
        set(pins) == names and bool(routes) == (target == "mirror"), "source coverage"
    )
    return routes or None, pins, paths, identity


def oracle(cases, paths, identity):
    check(duckdb.__version__ == "2.0.1", "oracle version")
    with duckdb.connect(config={"threads": 1, "memory_limit": "256MiB"}) as db:
        for src, data in identity.items():
            if src in paths:
                # The separate reference is local. Open each small source set
                # once, independently of the pinned index and range planner.
                if src == "cells-45":
                    # Keep the 1.35 billion row table on disk. Read only
                    # the columns required by the independent SQL oracle.
                    db.read_parquet([str(p) for p in paths[src]]).create_view(src)
                else:
                    db.execute(
                        f'CREATE TEMP TABLE "{src}" AS SELECT * FROM read_parquet(?)',
                        [[str(p) for p in paths[src]]],
                    )
            else:
                # The two largest inventories were verified by the writer
                # study. Recreate all rows from the independent generator
                # instead of listing hundreds of thousands of paths again.
                n = int(src)
                db.execute(
                    f'CREATE VIEW "{src}" AS SELECT (i*s)::INTEGER cell_id,'
                    f" IF(s=1,7,-i)::INTEGER feature_id, IF(s=1,1,i)::INTEGER value_count"
                    f" FROM range(1,{n + 1}) a(i), (VALUES(1),(-1)) b(s)"
                )
            # Finish the scalar result before creating the next Parquet view.
            ((n,),) = db.execute(f'SELECT count(*) FROM "{src}"').fetchall()
            check(data.setdefault("rows", n) == n, "row count")
        answers = {}
        for name, c in cases.items():
            for table, source in zip(("t", "u"), c.sources):
                db.execute(
                    f'CREATE OR REPLACE TEMP VIEW {table} AS SELECT * FROM "{source}"'
                )
            answers[name] = reference(db, c.query.sql)
    return dict(version=duckdb.__version__, sources=identity, answers=answers)


def command(c, engine, pins):
    spec = definition(
        pins[c.src],
        c.query.sql,
        readers=4,
        batch=c.batch,
        index_window=4,
        codec="zlib1",
        groups=c.groups,
        case=c.query if not c.op and engine == "duckdb" else None,
    )
    spec["options"].update(OPTIONS)
    spec.update(stage_tasks=c.window, peer_timeout_s=TIMEOUT, compact_control=c.compact)
    if c.merge_all:
        spec["merge_all"] = True
    if not c.reuse:
        spec["batch_ranges"] = False
    if c.other:
        spec["right_pin"] = pins[c.other]
    if c.fault in ("forget-map", "forget-prefix"):
        spec["peer_replay"] = True
    request = dict(spec=spec, reducers=c.fan)
    if c.op:
        request.update(action="relation", duckdb=engine == "duckdb")
    else:
        request.update(action="query", schedule=dict(fixed=4))
    if c.fault:
        request.update(fault=c.fault)
    return request


def attempt(c, engine, pins, call, expected):
    req = command(c, engine, pins)
    settings = req["spec"]
    row = call(req, timeout=TIMEOUT + 15)
    check(row["answer"] == expected, "ordered answer differs")
    check(
        row["handoff"] == "direct"
        and not row["scan"]
        and all(not t["put"] and not t["tx"] for t in row["traffic"].values()),
        "read-only indexed query required",
    )
    check(
        row["engine"] == engine and row["tasks"] == row["stats"]["consumed"], "coverage"
    )
    row["settings"] = dict(
        pool=settings["pool"],
        options=settings["options"],
        timeout=settings["peer_timeout_s"],
        window=settings["stage_tasks"],
        compact=c.compact,
        merge_all=c.merge_all,
        reuse=settings.get("batch_ranges", True),
        replay=settings.get("peer_replay", False),
        codec=settings["codec"],
        query=digest(settings["sql"].encode()),
        pins=[digest(encode(pins[src])) for src in c.sources],
    )
    return row


def collect(suite, dest):
    cases = SUITES[suite]
    target = "emulator" if suite.startswith("emulator") else "mirror"
    names = {n for c in cases.values() for n in c.sources}
    routes, pins, paths, identity = setup(names, target)
    refs = oracle(cases, paths, identity)
    records = dict(
        suite=suite,
        oracle=refs,
        rows=[],
        cases={k: asdict(c) for k, c in cases.items()},
    )
    print("reference", digest(encode(refs)), flush=True)
    with deployment(target, ice=routes, pins=tuple(pins.values()) if routes else (),
                    measure_interfaces=suite in METERED) as (
        call,
        nodes,
    ):
        records["nodes"] = nodes
        for j, (name, c) in enumerate(cases.items()):
            for r in range(c.repeats):
                for e in ENGINES[:: 1 if (r + j) % 2 == 0 else -1]:
                    print("start", name, e, r, flush=True)
                    host = host_sample()
                    row = attempt(c, e, pins, call, refs["answers"][name])
                    row.update(name=name, rep=r, host=host)
                    records["rows"].append(row)
                    x = row["exchange"]
                    print(
                        "ok",
                        name,
                        e,
                        r,
                        row["tasks"],
                        "tasks",
                        x.get("folds", 0),
                        "folds",
                        round(row["ns"] / 1e6, 3),
                        "ms",
                        row["driver_kib"],
                        "KiB",
                        flush=True,
                    )
                    with dest.with_suffix(".partial").open("ab") as f:
                        f.write(encode(row) + b"\n")
    with dest.open("xb") as f:
        f.write(gzip.compress(encode(records), mtime=0))
    print("verified", len(records["rows"]), nodes["peak_kib"], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("suite", choices=sorted(SUITES))
    p.add_argument("out", type=Path)
    args = p.parse_args()
    check(
        not args.out.exists() and not args.out.with_suffix(".partial").exists(),
        "new result required",
    )
    collect(args.suite, args.out)
