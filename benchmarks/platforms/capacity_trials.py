"""Paired, isolated S20/S17/S12 experiments. Operator script stays outside SQL."""

import argparse
import gzip
import json
import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import duckdb
from capacity_host import MacPacing
from capacity_lab import compute_limit
from direct_lab import check_host, deployment, host_sample
from fleet import disk
from mirror_fixture import Fragmented
from r2_pages import check, digest, encode
from round_matrix import Trial
from round_trials import ROOT, attempt, setup

ENGINES = ("zero", "duckdb")
WARM = dict(initial=1, cold=False, grow=1, withdraw=64, retire="folding")
MODES = {
    "one": dict(initial=1, cold=False),
    "four": dict(initial=4, cold=False),
    "warm": WARM,
    "cold": dict(WARM, cold=True, slow_ms=300),
    "merge": dict(WARM, cold=True, slow_ms=300, retire="merging"),
    "active": dict(WARM, cold=True, slow_ms=300, retire="reading", withdraw=56),
    "late": dict(WARM, cold=True, slow_ms=300, grow=52, retire="merging"),
    **{f"files-{n}": dict(initial=4, cold=False) for n in (2, 4, 8)},
    "auto": dict(initial=4, cold=False),
    "baseline": dict(initial=4, cold=False),
    "tracking": dict(initial=4, cold=False),
    "loss": dict(initial=4, cold=False, loss=1024),
}


def generated(n):
    # Bind a new length to independently cached physical files. Verify the SQL
    # on that exact prefix using a separate single-thread DuckDB connection.
    fixture = Fragmented(4097)
    fixture.n = n
    path = ROOT / "inventory"
    with closing(
        sqlite3.connect((path / "expected.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        rows = list(db.execute("select h,size from source order by i limit ?", (n,)))
    inputs = [path / "data" / h[:2] / (h + ".parquet") for h, _ in rows]
    check(
        len(rows) == n
        and all(
            p.stat().st_size == size and digest(p.read_bytes()) == h
            for p, (h, size) in zip(inputs, rows, strict=True)
        ),
        "cached physical prefix",
    )
    fixture.reference = dict(
        files=n,
        rows=2 * n,
        size=sum(i[1] for i in rows),
        manifest=digest(b"".join(bytes.fromhex(i[0]) for i in rows)),
    )
    check(
        fixture.sql == Trial(str(n)).query.sql and duckdb.__version__ == "2.0.1",
        "reference version",
    )
    with duckdb.connect(config={"threads": 1, "memory_limit": "128MB"}) as con:
        con.from_parquet(list(map(str, inputs))).create_view("t")
        check(con.execute(fixture.sql).fetchall() == [(n,)], "physical reference answer")
    ans = f"{n}\n"
    receipt = dict(bytes=len(ans), rows=1, preview=ans, sha=digest(ans.encode()))
    return fixture, receipt


def validate(row, expected, exercise):
    x = row["exchange"]
    check(
        row["answer"] == expected
        and row["stats"]["consumed"] == row["tasks"]
        and row["handoff"] == "direct"
        and not row["scan"],
        "invalid read",
    )
    check(
        x["folded_tasks"] + x["final_window"] == row["tasks"]
        if "folded_tasks" in x
        else x["final_window"] == row["tasks"],
        "stage coverage",
    )
    repeated = x.get("recreated_tasks", 0)
    check(
        row["tasks"] + repeated
        == row["launched"]
        == sum(x.get(f"slot_{i}_maps", 0) for i in range(4)),
        "assignment coverage",
    )
    check(
        x["peak_readers"] == (4 if exercise.get("grow") else exercise["initial"]),
        "wrong active reader count",
    )
    if exercise.get("grow"):
        check(
            x["drained"] == x["withdrawn"] == 3
            and x["admissions"] == 4
            and all(x.get(f"slot_{i}_maps", 0) > 0 for i in range(4)),
            "incomplete retirement",
        )
        if exercise["retire"] == "reading":
            check(x["active_on_withdrawal"] > 0, "no outstanding read")
        else:
            check(x["held_on_withdrawal"] == 3, "no withheld readers")
    for k, t in row["traffic"].items():
        check(
            t["put"] == t["tx"] == t["failed"] == t["retries"] == 0, "unexpected mutation or retry"
        )
        check(
            row["storage"]["totals"].get(k, dict(gets=0, size=0))
            == dict(gets=t["get"], size=t["rx"]),
            "independent storage meter mismatch",
        )
    check(
        row["charged_gets"] == row["data_gets"] + x.get("recreated_gets", 0)
        and row["charged_bytes"] == row["data_bytes"] + x.get("recreated_bytes", 0)
        and row["retries"] == repeated,
        "unplanned range retry",
    )
    if exercise.get("loss"):
        check(
            x["lost_readers"] == 1
            and x["recreated_tasks"] == 64
            and x["recreated_gets"] == 256
            and x["folds"] == 4
            and x["folded_tasks"] == 1024,
            "lost work outside active stage",
        )
    else:
        check(repeated == 0, "healthy read replayed")
    check(
        len(row["meters"]) == 6 and max(m["peak_kib"] for m in row["meters"][:-1]) <= 256 * 1024,
        "memory ceiling",
    )
    check(0 < row["ns"] <= row["deployment"]["query_ns"], "invalid query timer")


def study(suite):
    if suite == "retry":
        from mirror_trials import reference

        base = Trial("4097", fan=1, window=256)
        ref = reference("tiny", base)
        routes, source, _, identity = setup({base.src}, "mirror")
        check(identity == ref["sources"], "changed recovery input")
        cases = {k: base for k in ("baseline", "tracking", "loss")}
        return (
            dict(ice=routes, pins=tuple(source.values()), spill=192),
            source,
            ref["answers"]["tiny"],
            cases,
            dict(source=identity[base.src]),
            3,
        )
    if suite in ("burst", "cold"):
        fixture, expected = generated(257)
        cases = {
            k: Trial("257", window={"late": 48, "merge": 128}.get(k, 64), fan=1)
            for k in (
                ("one", "four", "warm") if suite == "burst" else ("cold", "active", "merge", "late")
            )
        }
        return (
            dict(generate=fixture),
            fixture,
            expected,
            cases,
            dict(source=fixture.reference),
            20 if suite == "burst" else 2,
        )
    if suite == "small":
        fixture, expected = generated(641)
        base = Trial("641", window=128, fan=1)
        kwargs, source, meta = dict(generate=fixture), fixture, fixture.reference
    elif suite == "cells":
        from mirror_trials import reference

        base = Trial("cells-45", key=2085, fan=1)
        ref = reference("cells", base)
        routes, source, _, identity = setup({base.src}, "mirror")
        meta = identity[base.src]
        meta["rows"] = ref["sources"][base.src]["rows"]
        check(identity == ref["sources"], "changed CELLxGENE inventory")
        expected = ref["answers"]["cells"]
        kwargs = dict(ice=routes, pins=tuple(source.values()))
    elif suite == "wide":
        from external_trials import inputs

        base = Trial("80", op=17, key=7, fan=1)
        routes, source, paths, identity = inputs({"wide": base})
        meta = identity[base.src]
        with duckdb.connect(config={"threads": 1, "memory_limit": "128MB"}) as db:
            db.from_parquet(list(map(str, paths[base.src]))).create_view("t")
            check(db.execute(base.query.sql).fetchall() == [(80,)], "wide physical reference")
        expected = dict(bytes=3, rows=1, preview="80\n", sha=digest(b"80\n"))
        kwargs = dict(ice=routes, pins=tuple(source.values()))
    else:
        raise ValueError("unknown suite")
    cases = {f"files-{n}": replace(base, batch=n) for n in (2, 4, 8)}
    cases["auto"] = replace(base, batch=8)
    return kwargs, source, expected, cases, dict(source=meta), 20


def collect(suite, out, *, resume=False, through=None, pacing=None):
    part = out.with_suffix(".partial")
    check(
        not out.exists() and (not part.exists() or resume) and out != part,
        "fresh destination required",
    )
    if pacing is not None:
        pacing.wait()
    else:
        check_host(cooldown=2, wait_s=300)
    kwargs, source, expected, cases, meta, reps = study(suite)
    result = dict(
        suite=suite, oracle=expected, **meta, rows=[], reps=reps, version=duckdb.__version__
    )
    previous = (
        [json.loads(line) for line in part.read_bytes().splitlines()] if part.exists() else []
    )
    check(len(previous) <= reps * len(cases) * 2, "extra trial in interrupted collection")
    if through:
        check(1 <= through <= reps, "invalid number of runs")
        if len(previous) >= through * len(cases) * 2 and through < reps:
            return
    result["resumed"] = len(previous)
    with deployment(
        "mirror", elastic=True, mib_s=64, storage="volume", pacing=pacing, **kwargs
    ) as (call, report):
        pins = {str(source.n): source.pin} if isinstance(source, Fragmented) else source
        result["nodes"] = report
        check(report["cap"] == compute_limit(), "different resource constraints")
        identity = None
        for rep in range(through or reps):
            labels = list(cases)
            start = rep % len(labels)
            for k in labels[start:] + labels[:start]:
                case = cases[k]
                ex = MODES[k]
                for e in ENGINES[:: (-1 if (rep + labels.index(k)) % 2 else 1)]:

                    def submit(req, **opts):
                        if k == "auto":
                            req["spec"]["packing"] = dict(mib=8, gets=8)
                        if suite == "retry":
                            req["spec"]["peer_disk_mib"] = 192
                            req["spec"]["retry_reader"] = k != "baseline"
                        return call(req, exercise=ex, **opts)

                    if len(result["rows"]) < len(previous):
                        r = previous[len(result["rows"])]
                        check(
                            (
                                r["suite"],
                                r["rep"],
                                r["name"],
                                r["engine"],
                                r["exercise"],
                                r["images"],
                            )
                            == (suite, rep, k, e, ex, report["images"])
                            and r["input_pins"] == [digest(encode(pins[case.src]))],
                            "changed experiment on resume",
                        )
                    else:
                        disk()
                        wait = pacing.wait() if pacing else check_host(cooldown=1, wait_s=300)
                        host = host_sample()
                        if pacing:
                            host["mac"] = pacing.last
                        r = attempt(case, e, pins, submit, expected)
                        r.update(
                            name=k,
                            rep=rep,
                            exercise=ex,
                            host=host,
                            wait_s=wait,
                            images=report["images"],
                            suite=suite,
                        )
                        with part.open("ab") as f:
                            f.write(encode(r) + b"\n")
                    validate(r, expected, ex)
                    check(("mac" in r["host"]) == bool(pacing), "changed Mac pacing on resume")
                    check(
                        all(("packing" in side) == (k == "auto") for side in r["inputs"]),
                        "wrong packing mode",
                    )
                    study_id = [r["input_pins"], r["plan_sha"], r["answer"]]
                    if not identity:
                        identity = study_id
                    check(identity == study_id, "pin, plan or answer changed")
                    good = next((t for t in result["rows"] if t["name"] != "loss"), None)
                    if good and k != "loss":
                        check(good["storage"] == r["storage"], "range multiset changed")
                    if k == "loss":
                        check(
                            good
                            and r["storage"]["totals"]["index"]
                            == good["storage"]["totals"]["index"],
                            "index read repeated",
                        )
                    result["rows"].append(r)
                    if len(result["rows"]) <= len(previous):
                        continue
                    print(
                        rep,
                        k,
                        e,
                        r["tasks"],
                        "tasks",
                        round(r["ns"] / 1e6, 2),
                        "ms",
                        sum(m["tx"] for m in r["meters"]),
                        "bytes",
                        flush=True,
                    )
    if through and through < reps:
        print("Checked prefix", len(result["rows"]), "queries", flush=True)
        return
    with out.open("xb") as f:
        f.write(gzip.compress(encode(result), mtime=0))
    print("Verified", len(result["rows"]), "queries", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("suite", choices=("burst", "cold", "small", "cells", "wide", "retry"))
    p.add_argument("out", type=Path)
    p.add_argument(
        "--resume",
        action="store_true",
        help="Continue an interrupted collection with matching images and pins",
    )
    p.add_argument("--through", type=int, help="Stop after this many complete repetitions")
    p.add_argument(
        "--pace-mac",
        action="store_true",
        help="Require 60 s of swap history and independent headroom checks, including during yellow pressure",
    )
    args = p.parse_args()
    collect(
        args.suite,
        args.out,
        resume=args.resume,
        through=args.through,
        pacing=MacPacing() if args.pace_mac else None,
    )
