"""Paired local placement checks. Authentication and real R2 are out of scope."""

import argparse
import gzip
import json
from pathlib import Path
from statistics import median

from direct_evidence import host_range, inspect_nodes
from direct_lab import check_host, deployment, host_sample
from mirror_fixture import SIZES, Fragmented
from mirror_store import LIMIT
from r2_pages import check, digest, encode, integer
from round_evidence import (
    FINGERPRINTS,
    ORACLES,
    bounds,
    interfaces,
    network,
    owners,
    read,
    selected,
)
from round_matrix import SUITES, TIMEOUT, Trial

CASES = {"tiny": "network-packed", "cells": "network-selective"}
ENGINES = ("zero", "duckdb")


def trial_case(label):
    if label in CASES:
        return SUITES["interfaces"][CASES[label]]
    check(label.isdecimal() and int(label) in SIZES, "unknown generated scale")
    return Trial(label)


def reference(label, c):
    """Pin both modes to reviewed answers derived without the mirror."""
    if label in CASES:
        original = read("interfaces")["oracle"]
        check(digest(encode(original)) == ORACLES["interfaces"], "unverified reference")
        source = original["sources"][c.src]
        answer = original["answers"][CASES[label]]
    else:
        fixture = Fragmented(int(c.src))
        check(fixture.sql == c.query.sql, "different reference query")
        source = dict(fixture.reference)
        answer = source.pop("answer")
    return dict(version="2.0.1", sources={c.src: source}, answers={label: answer})


def review(a):
    """Check the actual read plans, complete answers and container ceilings."""
    c = trial_case(a["case"])
    nodes, ref, rows = a["nodes"], a["oracle"], a["rows"]
    inspect_nodes(nodes, "mirror")
    m = nodes["mirror"]
    mode = m["storage"]
    check(
        mode in ("bind", "volume") and ref == reference(a["case"], c),
        "unexpected setup or answer reference",
    )
    check(type(a["reverse"]) is bool, "invalid trial order")
    host_range(rows)
    # Check against the pre-migration run as well as comparing new trials.
    # This also protects a single-placement audit against a different pin.
    previous = {}
    if a["case"] in CASES:
        previous = {
            r["engine"]: r for r in read("interfaces")["rows"] if r["name"] == CASES[a["case"]]
        }
    if mode == "volume":
        check(
            m["read_only"] is True and m["host_binds"] == m["compute_mounts"] == 0,
            "bad mount evidence",
        )
        check(
            0 <= integer(m["local_bytes"]) <= integer(m["reserved"], 0, LIMIT)
            and m["local_bytes"] <= m["bytes"]
            and m["setup_ns"] > 0
            and m["bytes"] > ref["sources"][c.src]["size"]
            and m["references"] > ref["sources"][c.src]["files"]
            and m["references"] >= integer(m["written"]) >= 0
            and (m["written"] == 0) == (m["local_bytes"] == 0),
            "invalid setup costs",
        )
    else:
        check(m == {"storage": "bind"}, "unexpected control mount evidence")
    generated = a["case"] not in CASES
    check(m.get("generated", False) is generated, "different fixture")
    check(not generated or mode == "volume", "generated input is volume only")
    pairs = integer(a["pairs"], 1, 10)
    order = [
        (i, e) for i in range(pairs) for e in ENGINES[:: (-1 if (i + a["reverse"]) % 2 else 1)]
    ]
    check(order == [(r["rep"], r["engine"]) for r in rows], "paired order changed")
    pins, plans, seen = {}, {}, set()
    costs = []
    for r in rows:
        if previous:
            old = previous[r["engine"]]
            check(
                all(
                    r[k] == old[k]
                    for k in (
                        "settings",
                        "plan_sha",
                        "inventory",
                        "tasks",
                        "index_gets",
                        "data_gets",
                        "index_bytes",
                        "data_bytes",
                    )
                ),
                "changed snapshot, plan, settings or traffic",
            )
        check(
            r["worker"] == FINGERPRINTS[r["engine"]]
            and r["name"] == a["case"]
            and r["answer"] == ref["answers"][r["name"]]
            and r["gather"]["rc"] == 0
            and 0 < r["ns"] < TIMEOUT * 10**9
            and 0 < r["driver_kib"] <= 256 * 1024,
            "unexpected answer or worker",
        )
        bounds("interfaces", c, r, pins)
        selected("interfaces", c, r, ref["sources"], plans)
        cost = network(c, r, owners(c, r, seen))
        cost.update(interfaces(r["interfaces"], cost))
        costs.append(cost)
    summary = dict(
        case=a["case"],
        storage=mode,
        pairs=pairs,
        gets=costs[0]["gets"],
        puts=0,
        bytes=costs[0]["storage"],
        tasks=rows[0]["tasks"],
        setup_bytes=m.get("local_bytes", 0),
        setup_ns=m.get("setup_ns", 0),
        identity=digest(encode([ref, pins, plans])),
    )
    check(
        all((v["gets"], v["storage"]) == (summary["gets"], summary["bytes"]) for v in costs),
        "unmatched object traffic",
    )
    for engine in ENGINES:
        trials = [(r, stats) for r, stats in zip(rows, costs, strict=True) if r["engine"] == engine]
        summary[engine] = dict(
            ms=median(r["ns"] for r, _ in trials) / 1e6,
            linux_tx=median(x["interfaceTx"] for _, x in trials),
        )
    return summary


def run(label, storage, out, pairs, reverse):
    from round_trials import attempt, setup

    partial = out.with_suffix(".partial")
    check(not out.exists() and not partial.exists() and out != partial, "fresh output required")
    check_host(cooldown=2)
    c = trial_case(label)
    ref = reference(label, c)
    if label in CASES:
        routes, pins, _, identity = setup({c.src}, "mirror")
        # Real-file setup verifies every digest. The independent row count
        # lives in the reviewed oracle, so don't rescan the table for it.
        if c.src == "cells-45":
            identity[c.src]["rows"] = ref["sources"][c.src]["rows"]
        check(identity == ref["sources"], "changed input inventory")
        kwargs = dict(ice=routes, pins=tuple(pins.values()))
    else:
        check(storage == "volume", "generated input is volume only")
        fixture = Fragmented(int(label))
        kwargs = dict(generate=fixture)
    a = dict(case=label, oracle=ref, pairs=pairs, reverse=reverse, rows=[])
    with deployment("mirror", storage=storage, measure_interfaces=True, **kwargs) as (call, nodes):
        if label not in CASES:
            pins = {label: fixture.pin}
        a["nodes"] = nodes
        for i in range(pairs):
            for e in ENGINES[:: (-1 if (i + reverse) % 2 else 1)]:
                check_host(cooldown=2)
                host = host_sample()
                print("begin", label, storage, i, e, flush=True)
                row = attempt(c, e, pins, call, ref["answers"][label])
                row.update(host=host, rep=i, name=label)
                a["rows"].append(row)
                with partial.open("ab") as f:
                    f.write(encode(row) + b"\n")
                print(
                    "checked", e, row["tasks"], "tasks", round(row["ns"] / 1e6, 2), "ms", flush=True
                )
    print(review(a))
    with out.open("xb") as f:
        f.write(gzip.compress(encode(a), mtime=0))


def compare(files):
    evidence = {}
    for path in files:
        a = json.loads(gzip.decompress(path.read_bytes()))
        summary = review(a)
        x = (summary["identity"], summary["gets"], summary["bytes"])
        check(
            evidence.setdefault(a["case"], x) == x,
            "different pin, plan, traffic or oracle between placements",
        )
        print(summary)


def stage(n, out, wait_s=60):
    """Exercise setup at high file counts without a query or a cloud service."""
    import mirror_volume
    from direct_lab import build
    from fleet import disk
    from lab import LAB
    from laboratory import guard

    guard()
    check((LAB / "mirror-only").exists(), "start a mirror-only lab")
    check(not out.exists(), "fresh output required")
    disk()
    check_host(cooldown=2, wait_s=wait_s)
    disk()
    fixture = Fragmented(n)
    paused_s = 0

    def readiness():
        nonlocal paused_s
        paused_s += check_host(cooldown=1, wait_s=wait_s)

    with mirror_volume.lease():
        receipt = mirror_volume.populate(
            build(False), mirror_volume.volume(), fixture, 0, readiness
        )
        receipt.update(
            files=n,
            manifest=fixture.reference["manifest"],
            pin=digest(encode(fixture.pin)),
            guard_wait_s=paused_s,
        )
    check_stage(receipt)
    with out.open("xb") as f:
        f.write(encode(receipt) + b"\n")
    print(receipt)


def check_stage(receipt):
    from mirror_store import SESSION
    from r2_pages import MIB, hexword

    ref = Fragmented(receipt["files"]).reference
    hexword(receipt["pin"])
    high = receipt["memory"]
    check(
        0 < integer(high["peak"]) <= 128 * MIB
        and all(
            0 <= integer(high[k]) <= high["peak"] for k in ("anon", "file", "slab_reclaimable")
        ),
        "invalid setup memory sample",
    )
    check(
        receipt["storage"] == "volume"
        and integer(receipt["guard_wait_s"]) >= 0
        and receipt["manifest"] == ref["manifest"]
        and receipt["references"] > ref["files"]
        and (receipt["references"] - 1) // SESSION + 1 == receipt["sessions"]
        and receipt["bytes"] > ref["size"]
        and 0 <= integer(receipt["written"]) <= receipt["references"]
        and 0 <= integer(receipt["local_bytes"]) <= receipt["bytes"]
        and (receipt["written"] == 0) == (receipt["local_bytes"] == 0)
        and receipt["local_bytes"]
        <= receipt["file_blocks_bytes"]
        <= integer(receipt["reserved"], 0, LIMIT)
        and receipt["referenced_blocks_bytes"]
        >= max(receipt["file_blocks_bytes"], receipt["bytes"])
        and integer(receipt["setup_ns"]) > 0,
        "unverified mirror setup",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_subparsers(dest="action", required=True)
    t = mode.add_parser("run")
    t.add_argument("case", choices=[*CASES, *map(str, SIZES)])
    t.add_argument("storage", choices=["bind", "volume"])
    t.add_argument("out", type=Path)
    t.add_argument("--pairs", type=int, choices=range(1, 11), default=1)
    t.add_argument("--reverse", action="store_true")
    load = mode.add_parser("stage")
    load.add_argument("files", type=int, choices=SIZES)
    load.add_argument("out", type=Path)
    load.add_argument(
        "--wait-host-s",
        type=int,
        default=60,
        help="Pause on a host warning for up to 0–300 s in steps of 5. Critical pressure always stops setup.",
    )
    mode.add_parser("audit").add_argument("files", type=Path, nargs="+")
    args = p.parse_args()
    if args.action == "audit":
        compare(args.files)
    elif args.action == "stage":
        stage(args.files, args.out, args.wait_host_s)
    else:
        run(args.case, args.storage, args.out, args.pairs, args.reverse)
