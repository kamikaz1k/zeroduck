"""Matched, read-only four-worker measurements on the private Linux mirror."""

from __future__ import annotations

import argparse
import base64
import gzip
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path
from time import monotonic_ns

import duckdb
from capacity_host import MacPacing
from capacity_lab import compute_limit
from direct_lab import check_host, deployment
from project_footer import Groups
from qa_cases import ALL_CASES as CASES
from qa_codes import producer
from qa_driver import Budget
from qa_fixtures import sales_file
from qa_native import verify
from qa_oracle import compare, duck, parse, reference, witness
from qa_publish import publish
from r2_pages import Local, check, digest, encode

BIN = Path(".build/vm-input/analytics")
CLOSED = Path(".build/census/stage-large1/closed")
HERE = Path(__file__).resolve().parent
RUN = "c36a46bc3ac12691"
WARM = {"initial": 4, "cold": False}
DEFAULT = Budget(scratch_mib=200, partial_mib=4, output_mib=8)
WORK = Path(".build/analytics")


def prefix(path, n):
    """Preserve physical column pages from the first n groups."""
    import pyarrow.parquet as pq

    pf = pq.ParquetFile(path)
    sizes = [pf.metadata.row_group(i).num_rows for i in range(pf.num_row_groups)]
    end = pf.metadata.row_group(n).column(0)
    length = end.dictionary_page_offset or end.data_page_offset
    with path.open("rb") as src:
        data = src.read(length)
        src.seek(-8, 2)
        footer = int.from_bytes(src.read(4), "little") + 8
        src.seek(-footer, 2)
        return data + Groups(src.read(), sizes).choose(range(n))


class Fixture:
    def __init__(self, folder):
        self.folder = folder
        self.facts = json.loads((folder / "fixture.json").read_bytes())
        self.pin = {"run": RUN}

    def __call__(self, emit):
        for kind in ("data", "index"):
            for p in sorted((self.folder / kind).iterdir()):
                emit((RUN, kind, p.name, p.stat().st_size), p)


def prepare(folder, census=True, lineitem=False):
    check(duckdb.__version__ == "2.0.1", "reference pin")
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "data").mkdir()
    lake = Local(folder / "index", folder / "data")
    files = []
    original = lake.put

    def observe(body, kind="index"):
        obj = original(body, kind)
        if kind == "data":
            files.append(folder / "data" / obj.sha)
        return obj

    lake.put = observe
    facts = {"tables": {}, "oracle": {}, "version": duckdb.__version__, "image": verify(BIN)}
    with producer(BIN) as codes:
        selected = (
            ("lineitem",) if lineitem else (("sales", "census") if census else ("sales",))
        )
        for table in selected:
            files.clear()
            if table == "sales":
                sources = (sales_file(i, 8192, 8, clustered=True) for i in range(8))
                detail = {"seed": 90131, "cluster_groups": 8}
                field = 1
            elif table == "lineitem":
                import qa_lineitem

                sources = qa_lineitem.blocks(folder)
                detail = {}
                field = 11
            else:
                sample = sorted(CLOSED.iterdir())[:4]
                check(len(sample) == 4, "need the physical CELLxGENE snapshot")
                sources = (prefix(p, 4) for p in sample)
                detail = {"parents": [p.name for p in sample], "groups_per_parent": 4}
                field = 2
            t = monotonic_ns()
            pin, meta = publish(
                lake, sources, table, field, codes, page_cap=2048, folder=folder
            )
            check(
                len(files) == meta["files"] and len(set(files)) == len(files),
                "duplicated physical input",
            )
            pin.update(mode="emulator", run=RUN)
            facts["tables"][table] = {
                "pin": pin,
                "meta": meta,
                "fixture": detail,
                "setup_ns": monotonic_ns() - t,
            }
            print(
                table,
                len(files),
                meta["groups"],
                meta["rows"],
                meta["size"],
                "bytes",
                flush=True,
            )
            with duckdb.connect(
                config={
                    "threads": 1,
                    "memory_limit": "128MiB",
                    "autoinstall_known_extensions": False,
                }
            ) as db:
                db.from_parquet(list(map(str, files))).create_view(table)
                check(
                    db.execute(f"select count(*) from {table}").fetchone() == (meta["rows"],),
                    "independent source size",
                )
                if table == "lineitem":
                    detail.update(qa_lineitem.confirm(db))
                for name, case in CASES.items():
                    if case.table != table:
                        continue
                    answer = reference(db, case.sql)
                    facts["oracle"][name] = answer
                    print(name, len(answer["rows"]), "result rows", flush=True)
    (folder / "fixture.json").write_bytes(encode(facts))


def check_row(row):
    for name in ("data", "index"):
        actual = row["storage"]["totals"].get(name, {"gets": 0, "size": 0})
        check(
            actual == {"gets": row[name + "_gets"], "size": row[name + "_bytes"]},
            "independent GET mismatch",
        )
    check(set(row["storage"]["totals"]) <= {"data", "index"}, "unknown storage request")
    check(
        len(row["meters"]) == 6
        and max(m["peak_kib"] for m in row["meters"][:-1]) <= 256 * 1024,
        "Linux memory limit",
    )
    tx = sum(m["tx"] for m in row["meters"])
    check(
        tx
        >= sum(row[k] for k in ("data_bytes", "index_bytes", "request_bytes", "reply_bytes")),
        "independent network byte count",
    )
    check(
        row["elapsed_ns"] > 0 and row["deployment"]["query_ns"] >= row["elapsed_ns"],
        "inverted clocks",
    )


def attempt(call, fixture, name, engine, rep, groups, *, profile=False, no_index=False):
    case = CASES[name]
    oracle = fixture.facts["oracle"][name]
    check(oracle["sql"] == case.sql, "oracle statement changed")
    budget = replace(DEFAULT, groups=groups)
    spec = {
        "pin": fixture.facts["tables"][case.table]["pin"],
        "sql": case.sql,
        "budget": asdict(budget),
        "control": name if engine == "duckdb" else None,
        "no_index": no_index,
    }
    row = call(
        {"action": "analytics", "spec": spec, "profile": profile}, exercise=WARM, timeout=200
    )
    data = base64.b64decode(row.pop("csv"), validate=True)
    check(
        row["answer"] == digest(data) and row["output_bytes"] == len(data),
        "damaged comparison result",
    )
    rows = (duck if engine == "duckdb" else parse)(data, oracle["types"])
    compare(rows, oracle)
    row.update(witness(rows, oracle))
    check(row["exact"] == witness(oracle["rows"], oracle)["exact"], "exact answer mismatch")
    row.update(
        name=name,
        engine=engine,
        rep=rep,
        capacity=groups,
        expected=digest(encode(oracle)),
        correct=True,
        statement=digest(case.sql.encode()),
        budget=asdict(budget),
    )
    if engine == "duckdb":
        # This version of the stock CLI has no logical spill counter.
        row["worker_spill"] = row["merge_spill"] = None
    check_row(row)
    return row


def collect(folder, output, reps, names, pacing):
    if not __debug__:
        raise RuntimeError("assertions required")
    fixture = Fixture(folder)
    facts = fixture.facts
    if "lineitem" in facts["tables"]:
        check(
            facts["tables"]["lineitem"]["fixture"].get("bloom_filters") is False,
            "regenerate LINEITEM without external Bloom data for sparse CLI staging",
        )
    check(
        verify(BIN) == facts["image"] and facts["version"] == duckdb.__version__, "wrong build"
    )
    items = [(n, 4096) for n in names or facts["oracle"]]
    if "accounts" in dict(items):
        items.append(("accounts", 256))
    check(
        not output.exists() and not output.with_suffix(".jsonl").exists(),
        "fresh evidence path required",
    )
    result = {
        "version": facts["version"],
        "source": facts["tables"],
        "reps": reps,
        "profiles": [],
        "bypass": [],
        "oracle": {k: digest(encode(v)) for k, v in facts["oracle"].items()},
        "witness": {k: witness(v["rows"], v) for k, v in facts["oracle"].items()},
        "budget": asdict(DEFAULT),
        "rows": [],
        "image": facts["image"],
    }
    plans = {}
    with deployment(
        "mirror",
        elastic=True,
        analytics=True,
        mib_s=64,
        storage="volume",
        pacing=pacing,
        generate=fixture,
        spill=192,
    ) as (call, report):
        result["nodes"] = report
        check(report["cap"] == compute_limit(), "unexpected deployment")
        if "accounts" in dict(items) or "q1" in dict(items):
            # Warm up both controls, including the pinned CLI hash check.
            # Sampling is kept out of all reported latency comparisons.
            for engine in ("zero", "duckdb"):
                if pacing:
                    pacing.wait()
                else:
                    check_host(cooldown=2)
                name, slots = ("q1", 4096) if "q1" in dict(items) else ("accounts", 256)
                row = attempt(call, fixture, name, engine, -1, slots, profile=True)
                if pacing:
                    row["mac"] = pacing.last
                result["profiles"].append(row)
                print("untimed resource profile", engine, row["profile"], flush=True)
        for rep in range(reps):
            start = rep % len(items)
            for name, groups in items[start:] + items[:start]:
                for engine in ("zero", "duckdb")[
                    :: (-1 if (rep + items.index((name, groups))) % 2 else 1)
                ]:
                    if pacing:
                        pacing.wait()
                    else:
                        check_host(cooldown=2)
                    row = attempt(call, fixture, name, engine, rep, groups)
                    if pacing:
                        row["mac"] = pacing.last
                    match = (row["plan"], row["assignment"], row["storage"])
                    check(plans.setdefault(name, match) == match, "different plans or ranges")
                    result["rows"].append(row)
                    with output.with_suffix(".jsonl").open("ab") as fp:
                        fp.write(encode(row) + b"\n")
                    print(
                        rep,
                        name,
                        groups,
                        engine,
                        round(row["elapsed_ns"] / 1e6, 1),
                        "ms",
                        row["data_gets"],
                        "data GETs",
                        row["data_bytes"],
                        "data bytes",
                        sum(m["tx"] for m in row["meters"]),
                        "TX",
                        flush=True,
                    )
        # Correctness-only controls for overlap and absence. Bypass
        # pruning on the small sales files, outside all timed comparisons.
        for name in ("sales", "missing"):
            if name not in dict(items):
                continue
            for engine in ("zero", "duckdb"):
                if pacing:
                    pacing.wait()
                else:
                    check_host(cooldown=2)
                row = attempt(call, fixture, name, engine, -2, 4096, no_index=True)
                if pacing:
                    row["mac"] = pacing.last
                check(
                    row["groups"] == row["source_groups"] and not row["pruned"],
                    "incomplete bypass",
                )
                result["bypass"].append(row)
                print("unpruned check", name, engine, row["groups"], "groups", flush=True)
    with output.open("xb") as out:
        out.write(gzip.compress(encode(result), mtime=0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "run"])
    parser.add_argument("--fixture", type=Path, default=WORK / "paired")
    parser.add_argument("--output", type=Path, default=WORK / "measure.json.gz")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--quick", action="store_true", help="sales only")
    mode.add_argument("--lineitem", action="store_true", help="TPC-H SF1 lineitem only")
    parser.add_argument("--reps", type=int, choices=range(1, 11), default=3)
    parser.add_argument("--queries", nargs="+", choices=CASES)
    args = parser.parse_args()
    pacing = MacPacing() if sys.platform == "darwin" else None
    print("Checking disk, load and swap headroom before", args.action, flush=True)
    if pacing:
        pacing.wait()
    else:
        check_host(cooldown=2)
    if args.action == "prepare":
        prepare(args.fixture, not args.quick, args.lineitem)
    else:
        collect(args.fixture, args.output, args.reps, args.queries, pacing)


if __name__ == "__main__":
    main()
