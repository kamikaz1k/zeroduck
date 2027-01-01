"""Offline audit and dashboard summaries of matched indexed SQL trials.

No network, dataset, credential, Docker or DuckDB installation is needed.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from dataclasses import asdict, replace
from pathlib import Path
from statistics import geometric_mean, median

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
RESULTS = BENCH / "results/analytics"
DASHBOARD = BENCH / "results/movielens/status.json"
for directory in ("remote_stream", "platforms", "movielens"):
    sys.path.insert(0, str(BENCH / directory))

from capacity_host import permits
from qa_cases import CASES, LINEITEM
from qa_driver import Budget
from qa_oracle import witness
from qa_pages import estimate
from r2_pages import MIB, check, digest, encode, hexword, integer

ENGINES = ("zero", "duckdb")
# Keep this historical sales/Census study tied to the binaries it timed.
ORIGINAL_IMAGE = "6b05c89bb6a319819368cae62420901ee439143eb2d6b09e4ddebe11d0520792"
# SF1 distributed study at 1826513. A newer local reader cannot attest to these runs.
LINEITEM_IMAGE = "244363b414522cf7bb2bcd589e03825c0bfaa4cd43cae9a8ef42dadb1215a159"
# The archived measurements used single-message partials.
LIMITS = Budget(scratch_mib=200, partial_mib=4, output_mib=8)
PHYSICAL = {
    "sales": (
        8,
        64,
        524288,
        15861129,
        "d51e3005f07f6a2eca69953a82b2169a41cd6e965fefa874ff582b7effc902d4",
    ),
    "census": (
        4,
        16,
        14998952,
        39484087,
        "616918bdaaa57d6601b4e44967bd6b054f8f5bf34fcaa844c61d200d145af504",
    ),
}
LABELS = {
    "sales": "Revenue by region and category",
    "measures": "Two keys and eight measures",
    "text": "Text and quantity filters",
    "summary": "Five totals",
    "rows": "First 50 projected rows",
    "missing": "Key absent from the index",
    "features": "Two sparse features",
    "cells": "Top cells after filtering",
    "accounts": "Top accounts in memory",
    "spill": "Top accounts with spill",
}
SCHEDULE = [(n, 4096) for n in sorted(CASES)] + [("accounts", 256)]
SF1_SCHEDULE = [(n, 4096) for n in sorted(LINEITEM)]
SF1_LABELS = {
    "q1": "Q1 · Price and volume by return flag and status",
    "q6": "Q6 · Discount revenue",
    "bounds": "Change the dates and the discount range",
    "shipping": "Conditional totals by shipping mode",
    "one_day": "Look up a single leap day",
}
SF1_PHYSICAL = {
    "lineitem": (
        8,
        96,
        6_001_215,
        207_667_045,
        "e2248fc6c229557c869636b9644f805149780acb513da19e2986de5006f4bc78",
    ),
}


def check_lineitem(receipt):
    """Keep the reference independent of the claims inside a trial."""
    source = receipt["source"]["lineitem"]
    check(
        digest(encode([source["meta"], source["pin"], source["fixture"]]))
        == "8d6594928ace3a564a74f33ce6e57fad6b657c967a3dac4b9f964d4ac31bfe6e",
        "different LINEITEM layout, index or catalog",
    )
    answers = json.loads((RESULTS / "lineitem-answers.json").read_bytes())
    check(
        digest(encode(answers))
        == "3ed119660727a391fcdb4c6ac3129b1158bbe2ba7663829329aec88a912b85a3",
        "different reference results",
    )
    check(
        receipt["oracle"] == {n: digest(encode(a)) for n, a in answers.items()}
        and receipt["witness"] == {n: witness(a["rows"], a) for n, a in answers.items()}
        and all(a["sql"] == LINEITEM[n].sql for n, a in answers.items()),
        "wrong SF1 answer or SQL",
    )
    ref = json.loads((RESULTS.parent / "tpch/sf1-reference.json").read_bytes())
    for n in (1, 6):
        query = ref["queries"][n - 1]
        answer = answers[f"q{n}"]
        check(
            query["sql_sha256"] == digest(answer["sql"].encode())
            and query["answer_rows"] == len(answer["rows"]),
            "different TPC-H statement",
        )


def audit_nodes(receipt, *, lineitem=False):
    cases = LINEITEM if lineitem else CASES
    physical = SF1_PHYSICAL if lineitem else PHYSICAL
    meta = receipt["nodes"]
    control = digest((BENCH / "scatter/duck_control.py").read_bytes())
    check(
        meta["cap"]
        == {
            "cpu": 1,
            "ram": 256 * MIB,
            "swap": 0,
            "tmp": 340 * MIB,
            "oom": 0,
            "control": control,
        },
        "reference constraints changed",
    )
    check(
        (meta["target"], meta["delay_ms"], meta["mib_s"], meta["spill_mib"])
        == ("mirror", 0, 64, 192),
        "wrong storage or placement",
    )
    check(
        all(hexword(v, 16) for v in meta["images"]) and len(set(meta["images"])) == 2,
        "missing worker or coordinator",
    )
    fixture = meta["mirror"]
    check(
        fixture["read_only"]
        and fixture["generated"]
        and fixture["host_binds"] == fixture["compute_mounts"] == 0,
        "unsafe fixture",
    )
    check(
        receipt["version"] == "2.0.1" and receipt["budget"] == asdict(LIMITS),
        "unexpected version or resource budget",
    )
    check(
        receipt["image"] == (LINEITEM_IMAGE if lineitem else ORIGINAL_IMAGE),
        "unrecognized native programs",
    )
    check(
        set(receipt["source"]) == set(physical) and set(receipt["oracle"]) == set(cases),
        "incomplete inputs",
    )
    for table, expected in physical.items():
        source = receipt["source"][table]
        m = source["meta"]
        pin = source["pin"]
        check(
            tuple(m[k] for k in ("files", "groups", "rows", "size", "source")) == expected
            and m["mandatory"] == 0
            and m["schema"][0] == table,
            "wrong source identity",
        )
        check(
            pin["identity"] == m["identity"]
            and pin["identity"]["manifest"] == m["source"]
            and pin["mode"] == "emulator"
            and pin["format"] == "ZQA1",
            "wrong catalog",
        )
    if lineitem:
        check_lineitem(receipt)
    return meta


def audit_row(receipt, row, seen, *, bypass=False, lineitem=False):
    name, engine = row["name"], row["engine"]
    key = (name, row["capacity"])
    check(
        key in (SF1_SCHEDULE if lineitem else SCHEDULE) and engine in ENGINES,
        "unknown comparison",
    )
    case = (LINEITEM if lineitem else CASES)[name]
    budget = replace(LIMITS, groups=key[1])
    check(
        row["budget"] == asdict(budget) and row["reservation"] == budget.reserve(4),
        "unmatched reservations",
    )
    check(permits(row["mac"]), "missing Mac headroom")
    check(
        row["correct"] is True
        and row["object_writes"] == 0
        and row["expected"] == hexword(receipt["oracle"][name])
        and row["image"] == receipt["image"]
        and row["statement"] == digest(case.sql.encode()),
        "unverified answer or storage write",
    )
    for k in ("answer", "exact", "plan", "assignment"):
        hexword(row[k])
    for k in (
        "rows",
        "result_rows",
        "files",
        "groups",
        "hit_groups",
        "forced_groups",
        "tasks",
        "data_bytes",
        "index_bytes",
        "data_gets",
        "index_gets",
        "request_bytes",
        "reply_bytes",
        "partial_bytes",
        "output_bytes",
        "control_stage",
        "worker_ns",
        "bind_ns",
        "elapsed_ns",
    ):
        integer(row[k])
    m = receipt["source"][case.table]["meta"]
    check(
        [row[k] for k in ("source_rows", "source_groups", "source_bytes")]
        == [m[k] for k in ("rows", "groups", "size")],
        "wrong source dimensions",
    )
    indexed = not lineitem or name == "one_day"
    if lineitem:
        check(row["key_count"] == int(indexed), "wrong date key count")
    check(
        row["pruned"] is (indexed and not bypass)
        and (1 <= row["key_count"] <= 16 if indexed else row["key_count"] == 0)
        and (
            row["groups"] == m["groups"] and row["rows"] == m["rows"]
            if bypass or not indexed
            else row["groups"] <= row["hit_groups"]
        )
        and row["forced_groups"] == 0
        and row["files"] <= row["tasks"] <= row["groups"] <= m["groups"]
        and row["peak_inflight"] <= min(4, row["tasks"]),
        "scan limits",
    )
    check(
        0 < row["index_bytes"] <= budget.index_mib * MIB
        and 0 < row["index_gets"] <= budget.index_gets
        and row["data_gets"] <= budget.data_gets
        and row["data_bytes"] <= min(m["size"], budget.data_mib * MIB)
        and row["partial_bytes"] <= row["tasks"] * budget.partial_mib * MIB
        and row["request_bytes"] + row["reply_bytes"] <= budget.exchange_mib * MIB
        and 0 < row["output_bytes"] <= budget.output_mib * MIB,
        "query transfer limits",
    )
    check(
        0
        < row["bind_ns"]
        < row["elapsed_ns"]
        <= min(budget.seconds * 10**9, row["deployment"]["query_ns"]),
        "query clock",
    )
    check(
        row["deployment"]["worker_ns"] == 4 * row["deployment"]["query_ns"],
        "worker time",
    )
    check(
        row["result_rows"] > 0
        and (name == "missing" and not bypass) == (row["tasks"] == row["data_gets"] == 0),
        "empty or unexpectedly scanned case",
    )
    storage = row["storage"]
    hexword(storage["ranges"])
    expected = {
        k: {"gets": row[k + "_gets"], "size": row[k + "_bytes"]}
        for k in ("data", "index")
        if row[k + "_gets"]
    }
    check(storage["totals"] == expected, "storage counter mismatch")
    fields = (
        "columns",
        "key_count",
        "rows",
        "groups",
        "files",
        "tasks",
        "plan",
        "assignment",
        "storage",
        "hit_groups",
        "forced_groups",
        "result_rows",
        "exact",
    )
    matched = [row[k] for k in fields]
    check(
        seen.setdefault((name, bypass), matched) == matched,
        "different ranges, plan or answer",
    )
    meters = row["meters"]
    check(len(meters) == 6, "missing slot")
    for m in meters:
        for value in m.values():
            integer(value)
    check(all(0 < m["peak_kib"] <= 256 * 1024 for m in meters[:5]), "memory limit")
    tx = sum(m["tx"] for m in meters)
    check(
        tx
        >= sum(row[k] for k in ("data_bytes", "index_bytes", "request_bytes", "reply_bytes")),
        "interface byte counts",
    )
    reserved = row["reservation"]
    if engine == "zero":
        integer(row["worker_spill"], 0, row["tasks"] * reserved["worker_scratch"])
        integer(row["merge_spill"], 0, reserved["merge_scratch"])
        check(row["control_stage"] == 0, "unexpected staging")
        if lineitem:
            check(
                row["worker_spill"] == row["merge_spill"] == 0, "unexpected small result spill"
            )
        if name == "accounts":
            check(
                (row["worker_spill"] > 0) == (row["merge_spill"] > 0) == (key[1] == 256),
                "missing spill or fast path",
            )
    else:
        check(
            row["worker_spill"] is row["merge_spill"] is None
            and row["data_bytes"]
            <= row["control_stage"]
            <= row["tasks"] * reserved["worker_scratch"],
            "reference scratch accounting",
        )
    return "spill" if key[1] == 256 else name


def describe(rows):
    def mid(fn, digits=1):
        return round(median(fn(r) for r in rows), digits)

    return {
        "ms": mid(lambda r: r["elapsed_ns"] / 1e6, 3),
        "times": [round(r["elapsed_ns"] / 1e6, 3) for r in rows],
        "tx": mid(lambda r: sum(m["tx"] for m in r["meters"])),
        "cpu": mid(lambda r: sum(m["cpu_us"] for m in r["meters"][:-1]) / 1000),
        "wire": mid(lambda r: r["reply_bytes"] + r["request_bytes"]),
        "partial": mid(lambda r: r["partial_bytes"]),
        "written": mid(lambda r: sum(m["written"] for m in r["meters"][:-1])),
        "staged": mid(lambda r: r["control_stage"]),
        "spill": mid(lambda r: r["merge_spill"] + r["worker_spill"])
        if rows[0]["engine"] == "zero"
        else None,
    }


def check_values(receipt, *, lineitem=False):
    ref = receipt["witness"]
    check(set(ref) == set(LINEITEM if lineitem else CASES), "missing reference answers")
    for row in receipt["rows"] + receipt["profiles"] + receipt["bypass"]:
        expected = ref[row["name"]]
        check(
            row["exact"] == expected["exact"] and row["result_rows"] == expected["result_rows"],
            "different exact cells, order or NULLs",
        )
        actual, target = row["averages"], expected["averages"]
        check(
            len(actual) == len(target)
            and all(
                math.isfinite(a)
                and math.isfinite(b)
                and math.isclose(a, b, rel_tol=1e-14, abs_tol=1e-15)
                for a, b in zip(actual, target, strict=True)
            ),
            "wrong averages",
        )


def summarize(receipt, *, lineitem=False):
    nodes = audit_nodes(receipt, lineitem=lineitem)
    check_values(receipt, lineitem=lineitem)
    schedule = SF1_SCHEDULE if lineitem else SCHEDULE
    seen = {}
    reps = integer(receipt["reps"], 3, 10)
    check(
        min(nodes[key]["free_gib"] for key in ("host_start", "host_end")) >= 48
        and nodes["mirror"]["storage"] == "volume",
        "fixture reserve",
    )
    results = defaultdict(lambda: defaultdict(list))
    profiles = {}
    for r in receipt["profiles"]:
        engine = r["engine"]
        check(
            audit_row(receipt, r, seen, lineitem=lineitem) == ("q1" if lineitem else "spill")
            and r["rep"] == -1
            and engine not in profiles,
            "incorrect sampled query",
        )
        profile = r["profile"]
        check(
            profile["period_ms"] == 5
            and len(profile["process_peaks"]) == 5
            and profile["ticks"] > 0
            and 0 <= profile["incomplete"] < profile["samples"]
            and 0 < profile["memory"] <= 1280 * MIB
            and 0 < profile["descriptors"]
            and (0 if lineitem and engine == "zero" else 1) <= profile["scratch"] <= 200 * MIB,
            "missing or impossible samples",
        )
        for memory, handles, scratch in profile["process_peaks"]:
            check(
                0 < memory <= 256 * MIB and 0 < handles and 0 <= scratch <= 40 * MIB,
                "process sample",
            )
        profiles[engine] = profile
    check(set(profiles) == set(ENGINES), "missing independent resource profile")
    expected = []
    for rep in range(reps):
        i = rep % len(schedule)
        for case in schedule[i:] + schedule[:i]:
            for e in ENGINES[::-1] if (rep + schedule.index(case)) % 2 else ENGINES:
                expected.append((rep, *case, e))
    rows = receipt["rows"]
    check(
        [(r["rep"], r["name"], r["capacity"], r["engine"]) for r in rows] == expected,
        "schedule changed or incomplete",
    )
    for r in rows:
        check("profile" not in r, "sampling in a timed run")
        label = audit_row(receipt, r, seen, lineitem=lineitem)
        results[label][r["engine"]].append(r)
    controls = receipt["bypass"]
    check(
        [(r["name"], r["engine"]) for r in controls]
        == ([] if lineitem else [(k, e) for k in ("sales", "missing") for e in ENGINES]),
        "missing bypass controls",
    )
    bypass = {}
    for r in controls:
        label = audit_row(receipt, r, seen, bypass=True)
        regular = results[label][r["engine"]][0]
        check(
            r["rep"] == -2
            and r["capacity"] == 4096
            and r["plan"] == regular["plan"]
            and r["exact"] == regular["exact"]
            and r["groups"] > regular["groups"]
            and r["data_bytes"] > regular["data_bytes"],
            "wrong bypass execution",
        )
        bypass[label] = {
            "data": r["data_bytes"],
            "index": r["index_bytes"],
            "gets": r["data_gets"] + r["index_gets"],
        }
    cases = {}
    for label, title in (SF1_LABELS if lineitem else LABELS).items():
        g = results[label]
        r = g["zero"][0]
        c = (LINEITEM if lineitem else CASES)[r["name"]]
        cases[label] = {
            "title": title,
            "sql": c.sql,
            "table": c.table,
            "groups": r["groups"],
            "total": r["source_groups"],
            "hits": r["hit_groups"],
            "result": r["result_rows"],
            "reads": r["rows"],
            "tasks": r["tasks"],
            "data": r["data_bytes"],
            "index": r["index_bytes"],
            "source": r["source_bytes"],
            "gets": r["index_gets"] + r["data_gets"],
            "index_gets": r["index_gets"],
            "bypass": bypass.get(label),
            "zero": describe(g["zero"]),
            "duckdb": describe(g["duckdb"]),
        }
    # Main summary counts each SQL statement once. Forced spill is a stress
    # variant. The missing-key check has no worker phase, so show it separately.
    main = [c for k, c in cases.items() if k not in ("spill", "missing")]
    ratios = [c["duckdb"]["ms"] / c["zero"]["ms"] for c in main]
    metrics = {
        "timed": len(rows),
        "reps": reps,
        "profiles": profiles,
        "count": len(main),
        "wins": sum(r > 1 for r in ratios),
        "geomean": round(geometric_mean(ratios), 3),
    }
    for e in ENGINES:
        metrics[e] = {
            k: round(sum(c[e][k] for c in main), 3) for k in ("ms", "cpu", "tx", "wire")
        }
    metrics["sum_ratio"] = round(metrics["duckdb"]["ms"] / metrics["zero"]["ms"], 3)
    metrics["bypass"] = len(controls)
    metrics["object_writes"] = sum(
        r["object_writes"] for r in rows + receipt["profiles"] + controls
    )
    metrics["index_bytes"] = sum(c["index"] for c in main)
    metrics["data_bytes"] = sum(c["data"] for c in main)
    metrics["gets"] = sum(c["gets"] for c in main)
    # The layout model is independent of the clock and network meter. It
    # first has to reproduce the observed whole-group GETs and bytes.
    if not lineitem:
        for name, model in estimate(read(RESULTS / "layout.json.gz"), receipt).items():
            cases[name]["pages"] = model
    return {"metrics": metrics, "cases": cases}


def read(path=RESULTS / "paired.json.gz"):
    with gzip.open(path, "rb") as f:
        return json.load(f)


def sf1():
    return summarize(read(RESULTS / "lineitem.json.gz"), lineitem=True)


def dashboard():
    """Compare the three independent rounds. Do not pool their timings."""
    current = read()
    result = summarize(current)
    early = read(RESULTS / "initial.json.gz")
    second = read(RESULTS / "cancellation.json.gz")
    summarize(second)
    history = []
    for label, sample in (
        ("Initial", early),
        ("Cancellation fix", second),
        ("Separate formats", current),
    ):
        audit_nodes(sample)
        for k in ("oracle", "image", "budget", "source", "version", "reps"):
            check(sample[k] == current[k], "changed comparison input")
        seen = {}
        times = defaultdict(lambda: defaultdict(list))
        for part in ("rows", "profiles"):
            for row, ref in zip(sample[part], current[part], strict=True):
                key = audit_row(sample, row, seen)
                check(
                    all(
                        row[k] == ref[k]
                        for k in (
                            "rep",
                            "name",
                            "engine",
                            "capacity",
                            "plan",
                            "assignment",
                            "storage",
                            "expected",
                            "result_rows",
                        )
                    ),
                    "changed historical workload",
                )
                if part == "rows":
                    times[key][row["engine"]].append(row["elapsed_ns"] / 1e6)
        medians = {k: {e: round(median(t[e]), 3) for e in ENGINES} for k, t in times.items()}
        main = [v for k, v in medians.items() if k not in ("spill", "missing")]
        geo = geometric_mean(c["duckdb"] / c["zero"] for c in main)
        summed = sum(c["duckdb"] for c in main) / sum(c["zero"] for c in main)
        history.append(
            {
                "label": label,
                "geomean": round(geo, 3),
                "sum_ratio": round(summed, 3),
                "ms": medians,
            }
        )
    result["history"] = history
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, nargs="?")
    parser.add_argument("--lineitem", action="store_true")
    parser.add_argument("--check-dashboard", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    filename = "lineitem.json.gz" if args.lineitem else "paired.json.gz"
    report = summarize(read(args.receipt or RESULTS / filename), lineitem=args.lineitem)
    if args.check_dashboard:
        archive = sf1() if args.lineitem else dashboard()
        check(report == {k: v for k, v in archive.items() if k != "history"}, "different round")
        check(
            archive
            == json.loads(DASHBOARD.read_bytes())["analytics"][
                "lineitem" if args.lineitem else "study"
            ],
            "stale dashboard",
        )
    if args.json:
        print(encode(report).decode())
    else:
        print(report["metrics"])
        for name, case in report["cases"].items():
            print(name, *(case[e]["ms"] for e in ENGINES), "ms", case["gets"], "GETs")
