"""Replay text, grouping and membership trials offline from anonymized receipts."""

import argparse
from collections import defaultdict
from math import isclose
from pathlib import Path
from random import Random
from statistics import median

from qa_join_report import CLI, FIXTURE, IMAGE, LABELS, LIMITS, audit_read
from qa_oracle import witness
from qa_report import (
    MIB,
    RESULTS,
    check,
    digest,
    encode,
    hexword,
    integer,
    permits,
    read,
)

DIRECT = {
    "base": "16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63",
    "text": "50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107",
    "duckdb": CLI,
}
TYPED = {
    "base": "90ae11dfb743e8267381ccd104bf90a4aa300c774a9467224f8246369bea5906",
    "keys": "31fc84fb82d15a4de505fcf1c50951ceb0825cbf6308921df919bebf8761c5dd",
    "duckdb": CLI,
}
MEMBERSHIP = {
    "base": TYPED["base"],
    "keys": TYPED["keys"],
    "equal": "1952125f3050a5ab94c0a4261457a21082945badaf327b4d458b75dded0934bd",
    "duckdb": CLI,
}
IN_SEEDS = {"membership-first": 345296, "membership": 415393}
PROGRAMS = {
    "base": IMAGE,
    "keys": "a7046ee33d77d87d4c587594dfc6117bc70ede77b4e8423b69404fc6dabb2539",
    "equal": "df5934ffa8b0da41a55c39e9d50bca125960b4cd72e8d0ec3de7c33ddb7a2190",
}
TYPED_DATA = {
    "keys": "68f42467ff61a2cb2a2080b89a72f6ae4c5018ba37af417b7b4a1c801c73b19b",
    "sf1": FIXTURE,
    **dict.fromkeys(IN_SEEDS, FIXTURE),
}
# Identity of the physical files, then the SQL and all permitted ranked answers.
SOURCES = {
    "original": (
        3_000_000,
        "4e9e1217ed50e9f3afe350666e421935bd0e8b6725e0e08cf8b0e78c72a90fcc",
        "357621562bb3e9289a5c0965d7708409821872d664ef2dd49da1f80102b290de",
    ),
    "heldout": (
        2_000_000,
        "592e9efb241a54bcbd0e19643bb96d4fe844e409e47039399f6d98de2031bae5",
        "a03db901929903cc6a5e313a0853ad009d29edb446216f38084cfe78420d34e1",
    ),
}
# Projected columns, compressed Parquet and local intermediate bytes.
SCANS = {
    "integer": ([1], 1382974, 393216),
    "tiny": ([2], 1070779, 98304),
    "repeated": ([3], 1401269, 393216),
    "plain": ([4], 4086426, 393216),
    "pair": ([2, 3], 2472048, 655360),
    "many": ([5], 6319356, 11518464),
    "coded_many": ([6], 4529174, 11518464),
}


def bindings(panel, g):
    typed = panel in TYPED_DATA
    readers = MEMBERSHIP if panel in IN_SEEDS else TYPED if typed else DIRECT
    check(
        g["limits"] == LIMITS
        and g["readers"] == readers
        and g["version"] == "v2.0.1 (Cyanoptera) 8d78114e90",
        "changed limits or executables",
    )
    if typed:
        check(
            digest(encode(g["fixture"])) == TYPED_DATA[panel],
            "changed analytical fixture",
        )
        if panel in IN_SEEDS:
            return readers, ["q12", "alternate", "all"], IN_SEEDS[panel]
        return readers, sorted(g["fixture"]["oracle"]), 19067
    split = "original" if panel in ("original", "mirror", "followup") else "heldout"
    n, data, answers = SOURCES[split]
    check(
        g["split"] == split
        and g["rows"] == n
        and g["oracle"] == "2.0.1"
        and g["writer"] == "26.0.1"
        and digest(encode(g["files"])) == data
        and digest(encode(g["answers"])) == answers,
        "changed ClickBench sample",
    )
    if panel == "followup":
        return readers, [["snappy", k] for k in ("q38", "q37", "q6", "q15")], 83916
    if split == "original":
        return readers, [["snappy", key] for key in sorted(g["answers"])], 83916
    for k, v in g["files"].items():
        check(
            g["files"][k.replace("snappy", "zstd")]["pages"] == v["pages"],
            "page mismatch",
        )
    return (
        readers,
        [
            [c, k]
            for c in ("zstd", "snappy")
            for k in ("q21", "path", "q13", "q14", "q15", "q6", "q5")
        ],
        83916,
    )


def audit_groups(stats, key):
    fields, size, partial = SCANS[key]
    check(
        stats["files"] == stats["tasks"] == 4
        and stats["source_groups"] == stats["groups"] == 16
        and stats["rows"] == stats["source_rows"] == 1048576
        and stats["source_bytes"] == 18802882
        and stats["columns"] == fields
        and stats["data_gets"] == 16
        and stats["data_bytes"] == size
        and stats["partial_bytes"] == partial
        and stats["index_bytes"] == 9794
        and stats["index_gets"] == 2
        and not stats["pruned"]
        and stats["peak_inflight"] == 1
        and stats["worker_spill"]
        == stats["merge_spill"]
        == stats["request_bytes"]
        == stats["reply_bytes"]
        == 0
        and stats["reservation"]
        == {
            "lanes": 1,
            "memory_reserve_mib": 512,
            "descriptor_reserve": 64,
            "merge_scratch": 0,
            "worker_scratch": 0,
        },
        "changed key work or budget",
    )
    integer(stats["worker_ns"], 1, stats["elapsed_ns"])


def typed_answer(row, key, g, panel):
    oracle = g["fixture"]["oracle"][key]
    check(
        row["case"] == key and row["statement"] == digest(oracle["sql"].encode()),
        "wrong query",
    )
    want = witness(oracle["rows"], oracle)
    actual = row["answer"]
    check(
        actual["result_rows"] == want["result_rows"]
        and actual["exact"] == want["exact"]
        and all(
            isclose(x, y, rel_tol=1e-14, abs_tol=1e-15)
            for x, y in zip(actual["averages"], want["averages"], strict=True)
        ),
        "incorrect grouped result",
    )
    stats = row["stats"]
    hexword(row["output"])
    if row["engine"] == "duckdb":
        check(stats is None, "invalid DuckDB stats")
        return
    image = PROGRAMS[row["engine"]]
    check(
        stats["answer"] == row["output"] and stats["image"] == image,
        "changed output or binary",
    )
    integer(stats["elapsed_ns"], 1, row["wall_ns"])
    if panel == "keys":
        audit_groups(stats, key)
    else:
        audit_read(stats, key, g["fixture"], image=image)


def audit(panel, evidence):
    """Independently reconstruct every order, including untimed warm-ups."""
    g, samples = evidence["setup"], evidence["samples"]
    readers, queries, seed = bindings(panel, g)
    typed = panel in TYPED_DATA
    membership = panel in IN_SEEDS
    repeat = panel != "direct"
    mirror = panel in ("mirror", "followup")
    passes = 1 + repeat + mirror
    reps = 8 if membership else {"followup": 24, "direct": 12}.get(panel, 6)
    check(
        g["seed"] == seed
        and g["reps"] == reps
        and g.get("repeat", False) is repeat
        and g.get("mirror", False) is mirror
        and g["queries"] == queries
        and len(samples) == (1 + reps) * passes * len(queries),
        "wrong schedule",
    )
    shuffled = list(readers)
    rng = Random(seed)
    rng.shuffle(shuffled)
    results = defaultdict(lambda: defaultdict(list))
    stream = iter(samples)
    for rep in range(reps + 1):
        rng.shuffle(queries)
        shift = rep % len(readers)
        order = shuffled[shift:] + shuffled[:shift]
        if rep // len(readers) % 2:
            order.reverse()
        for item in queries:
            codec, key = (None, item) if typed else item
            for run in range(passes):
                s = next(stream)
                if not run:
                    host = s["host"]
                expected = order[::-1] if run == 2 or (membership and run) else order
                check(
                    s["round"] == rep
                    and s.get("run", 0) == run
                    and s.get("codec") == codec
                    and s["key"] == key
                    and s["host"] == host
                    and permits(host)
                    and [r["engine"] for r in s["trials"]] == expected,
                    "unpaired trial or host pressure",
                )
                pair = []
                for r in s["trials"]:
                    integer(r["wall_ns"], 1)
                    integer(r["cpu_us"], 1)
                    integer(r["peak_so_far" if typed else "peak"], 1, 512 * MIB)
                    if typed:
                        typed_answer(r, key, g, panel)
                        if r["stats"] is not None:
                            stats = r["stats"]
                            assignment = (
                                stats["assignment"]
                                if "probe" not in stats
                                else (
                                    stats["probe"]["source"],
                                    stats["build"]["source"],
                                )
                            )
                            pair.append(
                                (
                                    assignment,
                                    *(
                                        stats[m]
                                        for m in (
                                            "partial_bytes",
                                            "data_bytes",
                                            "index_bytes",
                                            "plan",
                                            "answer",
                                        )
                                    ),
                                )
                            )
                    else:
                        case = g["answers"][key]
                        answer = r["answer"]
                        check(
                            [a[0] for a in answer] == case["ranks"]
                            and len({a[1] for a in answer}) == len(answer)
                            and all(a in case["allowed"] for a in answer),
                            "wrong group, rank or count",
                        )
                    if rep:
                        results[codec, key][run, r["engine"]].append(r)
                if pair:
                    check(
                        len(pair) == len(readers) - 1
                        and all(item == pair[0] for item in pair),
                        "changed ZeroDuck work",
                    )
    return results


TITLES = {
    "q5": "Q5 · Distinct users",
    "q6": "Q6 · Distinct phrases",
    "q9": "Q9 · Users per region",
    "q11": "Q11 · Users per phone model",
    "q13": "Q13 · Frequent phrases",
    "q14": "Q14 · Users per phrase",
    "q15": "Q15 · Engine and phrase pairs",
    "q21": "Q21 · URLs containing google",
    "q37": "Q37 · Filtered URLs",
    "q38": "Q38 · Filtered titles",
    "path": "URLs containing /search",
    "pair": "Two grouping fields",
    "repeated": "1,024 labels · dictionary",
    "plain": "Same 1,024 labels · plain",
    "integer": "1,024 integers",
    "tiny": "256 four-byte labels",
    "many": "30,000 labels · plain",
    "coded_many": "Same 30,000 labels · dictionary",
}
DIRECT_NOTES = {
    "q5": "Numeric control. This query counts user IDs. Short runs are sensitive to VM scheduling.",
    "q6": "Distinct search phrases use a separate counting path. This is a control for the grouping changes.",
    "q13": "The count belongs to a phrase, even when two files give the same phrase different IDs.",
    "q14": "Each accepted row contributes a user ID and a reference to a phrase.",
    "q15": "Rejected phrases can now be skipped using a zero marker in the same four bytes as a valid offset.",
    "q9": "A numeric control on unchanged ClickBench files.",
    "q11": "Groups by mobile model and counts distinct users inside each group.",
    "q37": "Counter 62 has real matches in shard 1. Two more files test skipping irrelevant groups.",
    "q38": "The same filters as Q37, grouping titles instead of URLs.",
}
PANELS = {
    "zstd": "2M ClickBench rows · Zstandard",
    "snappy": "2M ClickBench rows · Snappy",
    "original": "3M ClickBench rows · original Snappy",
    "keys": "1M synthetic rows · before the IN change",
    "membership": "TPC-H SF1 · IN confirmation",
    "membership-first": "TPC-H SF1 · first IN comparison",
    "sf1": "TPC-H SF1 · before the IN change",
    "repeat-zstd": "2M rows · Zstandard rerun",
    "repeat-snappy": "2M rows · Snappy rerun",
}
STUDIES = (
    "direct",
    "original",
    "keys",
    "sf1",
    "repeat",
    "mirror",
    "followup",
    *IN_SEEDS,
)


def note(panel, codec, key, values, run=0):
    if panel == "sf1":
        return (
            "One local worker. Both ZeroDuck executors read the same columns on the same pins. "
            "DuckDB reads the identical physical files."
        )
    if panel == "keys":
        worker = [
            median(x["stats"]["worker_ns"] for x in values[run, e]) / 1e6
            for e in ("base", "keys")
        ]
        partial = values[run, "keys"][0]["stats"]["partial_bytes"]
        label = "Second" if run else "First"
        return (
            f"{label}-pass worker time went from {worker[0]:.1f} to {worker[1]:.1f} ms. "
            f"Both versions sent {partial:,} bytes of partial results locally. "
            "The bars include the analytical driver and final merge."
        )
    if key in ("q21", "path"):
        return (
            "Zstandard can copy 16 bytes at once when the source is far enough behind and the destination has space."
            if codec == "zstd"
            else "Snappy avoids the Zstandard loop. It is a control for the URL search."
        )
    return DIRECT_NOTES[key]


def timing(values, engines, field, divisor, run=0):
    return [
        round(median(x[field] for x in values[run, e]) / divisor, 3) for e in engines
    ]


def paired(values, engines, first, field, divisor):
    # Mean of forward and reversed execution, then median across
    # complete rotations. The last ZeroDuck build and its predecessor
    # are always the two columns before DuckDB. No outlier filtering.
    pairs = [
        [
            (a[field] + b[field]) / (2 * divisor)
            for a, b in zip(values[first, e], values[first + 1, e], strict=True)
        ]
        for e in engines
    ]
    slower = sum(a < b for a, b in zip(*pairs[-3:-1], strict=True))
    return [round(median(group), 3) for group in pairs], slower


def dashboard(folder=RESULTS, studies=STUDIES):
    cases = {}
    timed = 0
    warmups = 0
    starts = []
    positions = []
    for name in studies:
        receipt = read(folder / f"strings-{name}.json.gz")
        rows = audit(name, receipt)
        samples = receipt["samples"]
        # One host check gates all consecutive passes for one workload.
        starts.extend(s["host"] for s in samples if not s.get("run"))
        warmups += sum(len(s["trials"]) for s in samples if not s["round"])
        if name == "original":
            # Compare each process with its own immediate repeat. There
            # are 60 observations per position, 20 for each engine.
            for index in range(3):
                ratios = [
                    a["trials"][index]["wall_ns"] / b["trials"][index]["wall_ns"]
                    for a, b in zip(samples[::2], samples[1::2], strict=True)
                    if a["round"]
                ]
                check(len(ratios) == 60, "incomplete position comparison")
                positions.append(round(median(ratios), 3))
        engines = TYPED if name in TYPED_DATA else DIRECT
        reps = receipt["setup"]["reps"]
        for (codec, key), values in rows.items():
            timed += sum(map(len, values.values()))
            if name in ("mirror", "followup"):
                c = cases["original-" + key]
                c[name], c[name + "_slower"] = paired(values, DIRECT, 1, "wall_ns", 1e6)
                continue
            if name in IN_SEEDS:
                times, slower = paired(values, MEMBERSHIP, 0, "wall_ns", 1e6)
                cpu, _ = paired(values, MEMBERSHIP, 0, "cpu_us", 1e3)
                cases[name + "-" + key] = {
                    "title": LABELS[key],
                    "panel": name,
                    "rounds": reps,
                    "ms": times,
                    "cpu": cpu,
                    "slower": slower,
                    "note": (
                        "No IN filter runs here. This checks the cost of an unchanged join."
                        if key == "all"
                        else "When a shipping method has the wrong length, it cannot match. The new IN path can skip that comparison."
                    ),
                }
                continue
            panel = (
                codec
                if name == "direct"
                else "repeat-" + codec
                if name == "repeat"
                else name
            )
            title = LABELS[key] if name == "sf1" else TITLES[key]
            c = cases[panel + "-" + key] = {
                "title": title,
                "panel": panel,
                "rounds": reps,
                "ms": timing(values, engines, "wall_ns", 1e6),
                "cpu": timing(values, engines, "cpu_us", 1e3),
                "note": note(name, codec, key, values),
            }
            if receipt["setup"].get("repeat"):
                c["next"] = timing(values, engines, "wall_ns", 1e6, 1)
                if name == "keys":
                    c["next_note"] = note(name, codec, key, values, 1)
    return {
        "method": "DuckDB 2.0.1. Fresh commands with local files and no network. Previous refers to the earlier ZeroDuck build.",
        "default": "zstd-q21",
        "positions": positions,
        "timed": timed,
        "warmups": warmups,
        "host": {
            "starts": len(starts),
            "elevated": sum(s["pressure"] == 2 for s in starts),
            "recent_swap": sum(s["swap_bytes"] > 0 for s in starts),
        },
        "panels": {
            k: v
            for k, v in PANELS.items()
            if any(c["panel"] == k for c in cases.values())
        },
        "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=RESULTS)
    report = dashboard(parser.parse_args().folder)
    for name, case in report["cases"].items():
        print(name, *case["ms"])
    print(report["timed"], "timed CLI answers verified")
    print(report["warmups"], "warm-ups verified", report["host"])
