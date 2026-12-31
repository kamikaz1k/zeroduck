"""Run only indexed queries through the fixed pool. Obtain a separate direct SQL oracle."""

import argparse
import gzip
from hashlib import file_digest
from pathlib import Path
from random import Random

from design import comparison
from direct_fixture import LOCAL, MIRROR
from direct_lab import deployment, host_sample
from fixtures_lab import inputs
from lab import LAB
from oracle import reference
from query_job import definition
from r2_pages import check, digest, encode, read_ticket
from relation_matrix import (
    ENGINES,
    EXTRA,
    FANS,
    LINK_DELAY_MS,
    LINK_MIB_S,
    LINK_REPEATS,
    REPEATS,
    TIMED,
    checks,
)
from writer_trials import scenarios

SKEW = Path(".build/iceflow/join1")


def originals(src):
    """Recover the independently generated file multiset, including aliases."""
    if src == "skew":
        paths = [
            SKEW / "data" / h[:2] / (h + ".parquet")
            for h in read_ticket(SKEW / "originals")
        ]
        check(len(set(paths)) == len(paths) == 32, "skew source count")
    elif src == "cells":
        entries = read_ticket(MIRROR / "inventory")
        check(len(entries) == 45, "unexpected cell inventory")
        paths = [LOCAL / h for h, _, _ in entries]
    else:
        paths = []
        for path in sorted((LAB / (src + "-objects")).iterdir()):
            with path.open("rb") as stream:
                if stream.read(4) == b"PAR1":
                    paths.append(path)
    for x in paths:
        with x.open("rb") as f:
            check(
                file_digest(f, "sha256").hexdigest() == x.name.removesuffix(".parquet"),
                "changed source",
            )
    if src in ("pin1", "pin2"):
        import pyarrow.parquet as pq
        from fixtures import tables

        def rows(groups):
            return tuple(row for group in groups for row in group)

        available = {}
        for path in paths:
            data = pq.ParquetFile(path).read()
            key = tuple(zip(*(c.to_pylist() for c in data.columns), strict=True))
            check(key not in available, "duplicate physical fixture")
            available[key] = path
        paths = [available[rows(g)] for g in tables(int(src[-1]))]
        check(
            len(paths) == 12 and len(set(paths)) == len(available) == 11,
            "alias changed",
        )
    elif src == "million":
        check(len(paths) == 16, "million key fixture")
    return paths


def oracle(target, cases):
    import duckdb

    check(duckdb.__version__ == "2.0.1", "reference version")
    refs = {}
    sources = {}

    def select(src):
        return "cells" if src.startswith("cells") else src

    files = {select(src): None for q in cases.values() for src in q.sources}
    for src in sorted(files):
        paths = files[src] = originals(src)
    for src, paths in files.items():
        with duckdb.connect(config={"threads": 1, "memory_limit": "256MiB"}) as db:
            db.read_parquet([str(path) for path in paths]).create_view("t")
            n = db.execute("SELECT COUNT(*) FROM t").fetchone()[0]
            sources[src] = dict(
                rows=n,
                files=len(paths),
                manifest=digest(encode([x.name for x in paths])),
            )
            cache = {}
            for name, case in cases.items():
                if select(case.src) != src:
                    continue
                key = (case.sql, case.other)
                if key not in cache:
                    if case.other:
                        db.execute("DROP VIEW IF EXISTS u")
                        rhs = files[select(case.other)]
                        db.read_parquet([str(path) for path in rhs]).create_view("u")
                    cache[key] = reference(db, case.sql)
                refs[name] = cache[key]
                print(
                    "oracle",
                    name,
                    refs[name]["rows"],
                    refs[name]["preview"] or refs[name]["sha"][:12],
                    flush=True,
                )
    return dict(
        version=duckdb.__version__, target=target, answers=refs, sources=sources
    )


def run(target, out, *, count, actual, only=None, edges=True, shared_link=False):
    check(not shared_link or target == "mirror", "storage simulation is local only")
    link = dict(delay_ms=LINK_DELAY_MS, mib_s=LINK_MIB_S) if shared_link else {}
    cases = dict(TIMED[target], **EXTRA[target])
    keys = only or list(TIMED[target])
    matrix = list(checks(target)) if edges else []
    used = {*keys, *(s[0] for s in matrix)}
    cases = {k: cases[k] for k in cases if k in used}
    routes = None
    sources = {s for q in cases.values() for s in q.sources}
    if target == "mirror":
        routes, loaded = scenarios({}, actual)
        pins = {
            src: loaded[src + "/selective"][0]
            for src in sources
            if src.startswith("cells")
        }
        if "skew" in sources:
            run_id = "c000000000000001"
            routes[run_id] = (SKEW / "pages", SKEW / "data")
            pins["skew"] = dict(read_ticket(SKEW / "pin"), mode="emulator", run=run_id)
    else:
        pins = {src: inputs(src)[0] for src in sources}
    refs = oracle(target, cases)
    archive = dict(
        target=target, oracle=refs, shared={}, rows=[], checks=[], count=count
    )
    rng = Random(1800019)
    if routes:
        routes = {p["run"]: routes[p["run"]] for p in pins.values()}
    with deployment(target, ice=routes, pins=tuple(pins.values()) if routes else (), **link) as (call, nodes):
        archive["nodes"] = nodes

        def attempt(name, engine, fan, rep, fault=None, groups=8192):
            case = cases[name]
            spec = definition(
                pins[case.src],
                case.sql,
                readers=4,
                batch=2 if target == "mirror" else 1,
                groups=groups,
                index_window=4,
                codec="zlib1",
            )
            spec["options"].update(
                data_mib=1024, reads=512, index_mib=16, index_gets=256
            )
            if case.other:
                spec["right_pin"] = pins[case.other]
            request = dict(
                action="relation", spec=spec, reducers=fan, duckdb=engine == "duckdb"
            )
            if fault:
                request["fault"] = fault
            label = f"{name}/{engine}/{fan}/{fault or 'clean'}"
            if rep < 1:
                print("check", label, flush=True)
            row = call(request)
            check(
                row["engine"] == engine and row["binding"] == case.binding,
                "wrong operator " + label,
            )
            check(row["answer"] == refs["answers"][name], "wrong result " + label)
            check(
                row["handoff"] == "direct"
                and not row["scan"]
                and not row["exchange"].get("uncertain_calls")
                and all(not v["put"] and not v["tx"] for v in row["traffic"].values()),
                "transfer " + label,
            )
            settings = comparison(spec)
            if case.other:
                settings["right_snapshot"] = digest(encode(pins[case.other]))
            check(
                settings == archive["shared"].setdefault(name, settings),
                "unmatched resource caps",
            )
            row.update(name=name, rep=rep, fan=fan, fault=fault)
            if rep:
                archive["checks" if rep < 0 else "rows"].append(row)
            return round(row["ns"] / 1e6)

        for name, fault, groups in matrix:
            for fan in FANS:
                for engine in ENGINES:
                    attempt(name, engine, fan, -1, fault, groups)
        for rep in range(count + 1):
            rng.shuffle(keys)
            for name in keys:
                trials = {}
                fans = list(FANS)
                rng.shuffle(fans)
                for fan in fans:
                    engines = ENGINES if (rep + fan // 2) % 2 else ENGINES[::-1]
                    for engine in engines:
                        trials[engine + str(fan)] = attempt(name, engine, fan, rep)
                print(
                    "paired",
                    target,
                    rep,
                    name,
                    trials,
                    host_sample()["free_gib"],
                    flush=True,
                )
    out.write_bytes(gzip.compress(encode(archive), mtime=0))
    print(
        "timed",
        len(archive["rows"]),
        "extra",
        len(archive["checks"]),
        "peaks",
        nodes["peak_kib"],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--target", required=True, choices=list(TIMED))
    p.add_argument("--actual", type=Path, default=Path(".build/iceflow/real3"))
    p.add_argument("--count", type=int)
    p.add_argument(
        "--shared-link",
        action="store_true",
        help="local HTTPS mirror only, 25 ms per GET and 32 MiB/s shared across storage reads",
    )
    p.add_argument("--only", nargs="+")
    p.add_argument("--skip-edges", action="store_true")
    a = p.parse_args()
    run(
        a.target,
        a.out,
        count=a.count
        if a.count is not None
        else (LINK_REPEATS if a.shared_link else REPEATS),
        actual=a.actual,
        only=a.only,
        edges=not a.skip_edges,
        shared_link=a.shared_link,
    )
