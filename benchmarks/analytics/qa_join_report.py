"""Independent replay of answer, resource, pairing and read checks. No VM needed."""

from __future__ import annotations

import json
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

from qa_cases import LOCAL_QUERIES as QUERIES
from qa_oracle import compare
from qa_report import (
    ENGINES,
    MIB,
    RESULTS,
    check,
    digest,
    encode,
    integer,
    permits,
    read,
)

IMAGE = "97ce89b67e8497d119c9486fe3c6f24787c31b2871363fd583ebf059057b529d"
CLI = "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627"
FIXTURE = "d0e2e5b033aa7c5b6caaab20700bfa09169d5180549ae116e5bdadfdbb7183fe"
LIMITS = {
    "affinity": [0],
    "network": ["lo"],
    "network_bytes": 0,
    "readonly": True,
    "cpu.max": "100000 100000",
    "memory.max": str(512 * MIB),
    "memory.swap.max": "0",
}
LABELS = {
    "q12": "Q12 · Shipping priority",
    "alternate": "Change the year and shipping methods",
    "all": "Count every shipment by order priority",
    "q1": "Q1 · Price and volume on one core",
    "q6": "Q6 · Discount revenue on one core",
}
# Independently summed from the Parquet layouts, before the study. The two
# shipping-mode predicates touch every group and one extra posting page.
READS = {
    "q1": ([5, 6, 7, 8, 9, 10, 11], 96, 53811878),
    "q6": ([5, 6, 7, 11], 192, 48549461),
    "q12": ([1, 11, 12, 13, 15], 288, 41616076),
    "alternate": ([1, 11, 12, 13, 15], 288, 41616076),
    "all": ([1, 5], 192, 13904501),
}


def audit_read(stats, name, fixture, capacity=64, *, image=IMAGE):
    joined = name not in ("q1", "q6")
    posted = name in ("q12", "alternate")
    fields, calls, amount = READS[name]
    left = stats["probe"] if joined else stats
    check(
        left["columns"] == fields
        and left["groups"] == 96
        and left["rows"] == 6001215
        and left["index_gets"] == 4 + posted
        and left["index_bytes"] == 160994 + 203 * posted
        and left["data_gets"] == calls
        and left["data_bytes"] == amount,
        "unexpected LINEITEM scan",
    )
    if joined:
        right = stats["build"]
        check(
            right["columns"] == [1, 6]
            and right["rows"] == 1500000
            and right["groups"] == 24
            and right["index_gets"] == 2
            and right["index_bytes"] == 23666
            and right["data_gets"] == 48
            and right["data_bytes"] == 6552396
            and stats["lookup_heads"] == 4 * MIB
            and stats["lookup_capacity"] == capacity * MIB,
            "unexpected ORDERS scan",
        )
        for part, table in ((left, "lineitem"), (right, "orders")):
            check(
                part["source"] == fixture["meta"][table]["source"], "different source"
            )
        for metric in ("data_gets", "index_gets", "data_bytes", "index_bytes"):
            check(stats[metric] == left[metric] + right[metric], "read total")
        check(
            integer(left["feed_ns"], 1)
            + integer(right["feed_ns"], 1)
            + integer(stats["bind_ns"], 1)
            <= stats["elapsed_ns"],
            "overlapping phase times",
        )
    for part, table in [(left, "lineitem")] + ([(right, "orders")] if joined else []):
        info = fixture["meta"][table]
        check(
            part["source_rows"] == info["rows"]
            and part["source_groups"] == info["groups"]
            and part["source_bytes"] == info["size"]
            and part["files"] == part["tasks"] == info["files"],
            "incorrect file coverage",
        )
    check(
        stats["image"] == image
        and stats["pruned"] == posted
        and stats["key_count"] == {"q12": 2, "alternate": 3}.get(name, 0)
        and stats["worker_spill"] == stats["merge_spill"] == 0
        and stats["reservation"]
        == {
            "lanes": 1,
            "memory_reserve_mib": 512,
            "descriptor_reserve": 64,
            "merge_scratch": 0,
            "worker_scratch": 0,
        },
        "unexpected analytical resource use",
    )


def audit(evidence):
    check(__debug__, "assertions required")
    source, setup = evidence["fixture"], evidence["setup"]
    check(
        setup["image"] == IMAGE
        and setup["limits"] == LIMITS
        and setup["duck_sha"] == CLI
        and digest(encode(source)) == setup["fixture"] == FIXTURE
        and source["version"] == "2.0.1"
        and source["reference"] == [1, 6, 12],
        "unrecognized local study",
    )
    hist = evidence["lookup"]["distribution"]
    check(
        hist
        == [
            ["1-URGENT", 300343],
            ["2-HIGH", 300091],
            ["3-MEDIUM", 298723],
            ["4-NOT SPECIFIED", 300254],
            ["5-LOW", 300589],
        ]
        and sum(n for _, n in hist) == 1500000
        and evidence["lookup"]["bytes"]
        == sum(n * (17 + len(s.encode())) for s, n in hist)
        == 38099829,
        "wrong priority lookup size",
    )
    ref = json.loads((RESULTS.parent / "tpch/sf1-reference.json").read_bytes())[
        "queries"
    ]
    for n in source["reference"]:
        case = source["oracle"][f"q{n}"]
        check(
            ref[n - 1]["sql_sha256"] == digest(case["sql"].encode())
            and ref[n - 1]["answer_rows"] == len(case["rows"]),
            "not an original query",
        )
    control = evidence["control"]
    check(
        control["limit"] == 32
        and control["rc"] == 2
        and control["output"] == 0
        and permits(control["host"]),
        "missing memory rejection",
    )
    too_small, fit = evidence["boundary"]
    check(
        too_small["limit"] == 36
        and too_small["rc"] == 2
        and too_small["output"] == 0
        and fit["case"] == "q12"
        and fit["engine"] == "zero"
        and fit["limits"] == LIMITS
        and fit["stats"]["lookup_capacity"] == 37 * MIB
        and fit["answer"] == source["oracle"]["q12"]["rows"]
        and permits(too_small["host"])
        and permits(fit["host"]),
        "wrong first successful memory step",
    )
    audit_read(fit["stats"], "q12", source, 37)
    reps = integer(evidence["reps"], 3, 12)
    samples = defaultdict(list)
    mix = random.Random(125601)
    seen = set()
    for rep in range(reps + 1):
        order = list(QUERIES)
        mix.shuffle(order)
        rows = evidence["rows"] if rep else evidence["warmup"]
        check(
            len(rows) == (reps if rep else 1) * 2 * len(order), "incomplete local pairs"
        )
        for i, name in enumerate(order):
            pos = (max(0, rep - 1) * len(order) + i) * 2
            engines = list(ENGINES)
            if (rep + list(QUERIES).index(name)) % 2:
                engines.reverse()
            for engine, row in zip(engines, rows[pos : pos + 2], strict=True):
                check(
                    (row["engine"], row["case"], row["rep"]) == (engine, name, rep),
                    "wrong local trial order",
                )
                check(
                    row["limits"] == LIMITS and permits(row["host"]),
                    "invalid resource cap",
                )
                integer(row["wall_ns"], 1)
                integer(row["cpu_us"], 1)
                integer(row["peak_so_far"], 1, 512 * MIB)
                case = source["oracle"][name]
                check(
                    case["sql"] == QUERIES[name]
                    and row["statement"] == digest(case["sql"].encode()),
                    "changed statement",
                )
                try:
                    compare(row["answer"], case)
                except AssertionError as error:
                    raise ValueError("wrong local result") from error
                if engine == "zero":
                    audit_read(row["stats"], name, source)
                    integer(row["stats"]["elapsed_ns"], 1, row["wall_ns"])
                    check(
                        row["stats"]["answer"] == row["output"],
                        "different native output",
                    )
                else:
                    check(row["stats"] is None, "incorrect read attribution")
                if rep:
                    samples[name, engine].append(row)
                    seen.add((name, engine, rep))
    check(len(seen) == len(evidence["rows"]), "duplicate times")
    return samples


def report(evidence=None):
    data = read(RESULTS / "local.json.gz") if evidence is None else evidence
    samples = audit(data)
    cases = {}
    for name, title in LABELS.items():
        oracle = data["fixture"]["oracle"][name]
        row = samples[name, "zero"][0]["stats"]
        build = row.get("build", {})
        probe = row.get("probe", row)
        groups = probe["groups"] + build.get("groups", 0)
        key = "local_" + name if name in ("q1", "q6") else name
        case = cases[key] = {
            "title": title,
            "sql": oracle["sql"],
            "result": len(oracle["rows"]),
            "groups": groups,
            "total": probe["source_groups"] + build.get("source_groups", 0),
            "source": probe["source_bytes"] + build.get("source_bytes", 0),
            "data": row["data_bytes"],
            "index": row["index_bytes"],
            "build": build.get("data_bytes", 0),
            "gets": row["index_gets"] + row["data_gets"],
        }
        for engine in ENGINES:
            runs = samples[name, engine]
            case[engine] = {
                "times": [round(r["wall_ns"] / 1e6, 3) for r in runs],
                "ms": round(median(r["wall_ns"] for r in runs) / 1e6, 3),
                "cpu": round(median(r["cpu_us"] for r in runs) / 1000, 3),
            }
        case["zero_wins"] = sum(
            z["wall_ns"] < d["wall_ns"]
            for z, d in zip(samples[name, "zero"], samples[name, "duckdb"], strict=True)
        )
        if build:
            # These are intervals in the host driver's critical path. Sending a
            # frame can block on the native process, so they include backpressure.
            times = defaultdict(list)
            for r in samples[name, "zero"]:
                s = r["stats"]
                times["wrapper"].append(r["wall_ns"] - s["elapsed_ns"])
                times["build"].append(s["build"]["feed_ns"])
                times["probe"].append(s["probe"]["feed_ns"])
                times["bind"].append(s["bind_ns"])
            case["phases_ms"] = {
                phase: round(median(values) / 1e6, 3) for phase, values in times.items()
            }
    return {
        "cases": cases,
        "metrics": {
            "timed": len(data["rows"]),
            "reps": data["reps"],
            "object_writes": 0,
            "lookup": data["lookup"]["bytes"],
        },
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "receipt", type=Path, nargs="?", default=RESULTS / "local.json.gz"
    )
    print(json.dumps(report(read(parser.parse_args().receipt)), indent=2))
