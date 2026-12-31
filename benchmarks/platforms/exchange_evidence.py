"""Offline audit of the original-file oracle, matching and every reported application hop."""

import gzip
import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from statistics import median

from direct_evidence import PINS, archive, inspect_nodes
from evidence import (
    DASHBOARD,
    FINGERPRINTS,
    MIB,
    RESULT,
    check,
    hexword,
    integer,
    saved,
)

QUERIES = dict(
    all=("million", "distinct"),
    cell=("cell", "selective"),
    small=("pin1", "complete"),
    overlap=("repeated", "dense-groups"),
    empty=("pin1", "empty"),
    nulls=("pin1", "null-keys"),
    signed=("pin1", "limits"),
    hot=("pin1", "winner"),
    ties=("pin1", "high"),
)
ENGINES = ("zero", "duckdb")
FANS = (1, 2, 4)


def oracle():
    refs = {**saved()["references"], **archive()[1]}
    results = {
        name: refs[fixture]["cases"][query]
        for name, (fixture, query) in QUERIES.items()
    }
    raw = b"-1,16\n" + b"".join(f"{j},1\n".encode() for j in range(9))
    results["top"] = dict(bytes=len(raw), sha=sha256(raw).hexdigest(), rows=10)
    return results


def check_row(r, common, expected, plans):
    name, fan, e = r["name"], r["fan"], r["engine"]
    check(r["worker"] == FINGERPRINTS[e] and fan in FANS, "exchange engine")
    check(
        common["options"]["scratch_mib"] == 48
        and common["options"]["result_mib"] == 64
        and common["pool"]["readers"] == r["readers"] == 4
        and common["pool"]["batch_files"] == r["batch"]
        and common["codec"] == "zlib1"
        and r["settings"] == f"{name}/{common['options']['groups']}",
        "resource mismatch",
    )
    check(
        not r["scan"] and not common["options"]["scan"] and r["handoff"] == "direct",
        "wrong route",
    )
    check(
        {k: r["answer"][k] for k in ("rows", "bytes", "sha")} == expected[name],
        "independent DuckDB mismatch",
    )
    plan = [
        hexword(r["plan_sha"]),
        r["groups"],
        r["files"],
        r["data_bytes"],
        r["index_bytes"],
        r["index_gets"],
        r["data_gets"],
    ]
    check(plan == plans.setdefault(name, plan), "unpaired projection")
    if name == "cell":
        check(
            common["snapshot"] == PINS["mirror"] and r["inventory"] == 45,
            "wrong physical pin",
        )
    for key in ("ns", "finish_ns", "waves_ns", "driver_kib", "worker_kib", "tasks"):
        integer(r[key], 1)
    check(
        r["stats"]["consumed"] == r["tasks"]
        and r["launched"] == r["tasks"] + r["retries"],
        "task accounting",
    )
    check(r["retries"] == int(r["fault"] == "map"), "unexpected map retry")
    check(
        r["rpc"]["peak_calls"] <= 4
        and r["rpc"]["instances"] <= 4
        and r["traffic"]["data"]["rx"] == r["charged_bytes"]
        and r["traffic"]["data"]["get"] == r["charged_gets"]
        and r["traffic"]["index"]["rx"] == r["index_bytes"]
        and all(v["put"] == v["tx"] == v["failed"] == 0 for v in r["traffic"].values()),
        "network accounting",
    )
    if e == "zero":
        check(
            max(r["worker_scratch"], r["stats"]["peak_scratch"]) <= 48 * MIB,
            "spill exceeds cap",
        )
        if name in ("all", "top") or common["options"]["groups"] == 8:
            check(r["stats"]["runs"] > 0, "expected forced spill")
    if fan == 1:
        check(
            "exchange" not in r and r["rpc"]["calls"] == r["launched"],
            "unexpected direct exchange",
        )
        return
    x = r["exchange"]
    extra = int(r["fault"] == "owner")
    check(
        x["fan"] == fan
        and not x.get("uncertain_calls")
        and x["owner_attempts"] == fan + extra
        and x["owner_rounds"] == 1 + extra
        and x["charged"] <= 512 * MIB
        and x["owner_wire"] <= x["owner_reply_bytes"] <= r["rpc"]["response_bytes"]
        and x["peer_reserved"] == x["peer_bytes"] + x["peer_requests"]
        and r["rpc"]["calls"] == r["launched"] + fan + extra + 4,
        "unmetered transfer",
    )
    owners = x["owners"]
    check(
        len(owners) == fan
        and x["candidates"] == sum(o["rows"] for o in owners)
        and x["rank_bytes"] == sum(o["part"]["size"] for o in owners)
        and len({hexword(o["scope"]) for o in owners}) == 1,
        "wrong generation",
    )
    check(len({hexword(o["request"]) for o in owners}) == fan, "repeated owner")
    for i, o in enumerate(owners):
        change = int(extra and i == 0)
        check(
            o["owner"] == i
            and o["tasks"] == o["stats"]["consumed"] == r["tasks"]
            and o["attempt"] == 1 + change
            and o["slot"] == i + change,
            "wrong owner assignment",
        )
    if not extra:
        for k in ("peer_bytes", "peer_requests", "local_bytes", "transfers"):
            check(sum(o["transfers"][k] for o in owners) == x[k], "lost hop")
        check(
            x["owner_wire"] == sum(o["part"]["wire"] for o in owners),
            "lost owner reply",
        )
    if name == "top":
        check(x["candidates"] == fan * 10, "top ten truncation")
    if name == "all":
        check(x["candidates"] == 1048577, "lost grouping keys")


def cell(rows):
    def med(fn):
        return round(median(fn(r) for r in rows))

    times = sorted(r["ns"] for r in rows)

    def hops(r):
        storage = sum(v["rx"] for v in r["traffic"].values())
        rpc = r["rpc"]["request_bytes"] + r["rpc"]["response_bytes"]
        x = r.get("exchange", {})
        peer = x.get("peer_bytes", 0) + x.get("peer_requests", 0)
        return storage, rpc, peer, storage + rpc + peer

    row = rows[0]
    x = row.get("exchange", {})
    return dict(
        p50=round(median(times) / 1e6, 1),
        p95=round(times[18] / 1e6, 1) if len(times) == 20 else None,
        storage=med(lambda r: hops(r)[0]),
        control=med(lambda r: hops(r)[1]),
        peer=med(lambda r: hops(r)[2]),
        network=med(lambda r: hops(r)[3]),
        result=row["answer"]["bytes"],
        rows=row["answer"]["rows"],
        candidates=x.get("candidates"),
        partial=row["partial_bytes"],
        gets=row["charged_gets"] + row["index_gets"],
        peakSpill=max(r["stats"].get("peak_scratch", 0) for r in rows)
        if row["engine"] == "zero"
        else None,
        mergeCPU=med(
            lambda r: (
                sum(
                    w["usage"]["user_us"] + w["usage"]["system_us"]
                    for w in r.get("exchange", {}).get("owners", [])
                )
                + r["gather"]["user_us"]
                + r["gather"]["system_us"]
            )
        ),
    )


def summary(folder=RESULT):
    expected = oracle()
    plans = {}
    groups = defaultdict(list)
    checks = 0
    peaks = {}
    for target, names in (
        ("emulator", ("small", "overlap", "all", "top")),
        ("mirror", ("cell",)),
    ):
        with gzip.open(folder / f"exchange-{target}.json.gz") as src:
            raw = src.read(8 * MIB + 1)
        check(len(raw) <= 8 * MIB, "oversize exchange archive")
        a = json.loads(raw)
        check(a["target"] == target and a["count"] == 20, "incorrect trial count")
        inspect_nodes(a["nodes"], target)
        peaks[target] = a["nodes"]["peak_kib"]
        seen = Counter()
        for r in a["rows"] + a["checks"]:
            check_row(r, a["shared"][r["settings"]], expected, plans)
            if r["rep"] == -1:
                checks += 1
                continue
            check(
                r["settings"] == r["name"] + "/8192" and not r["fault"],
                "changed timed setting",
            )
            seen[(r["name"], r["engine"], r["fan"], r["rep"])] += 1
            groups[r["name"], r["engine"], r["fan"]].append(r)
        check(
            seen == Counter(product(names, ENGINES, FANS, range(1, 21))),
            "missing or duplicated run",
        )
        if target == "emulator":
            shape = [
                (k, None, 8192) for k in ("empty", "nulls", "signed", "hot", "ties")
            ]
            shape.extend(
                [("small", "map", 8192), ("small", "owner", 8192), ("ties", None, 8)]
            )
            check(
                Counter(
                    (
                        r["engine"],
                        r["fan"],
                        (
                            r["name"],
                            r["fault"],
                            a["shared"][r["settings"]]["options"]["groups"],
                        ),
                    )
                    for r in a["checks"]
                )
                == Counter(product(ENGINES, (2, 4), shape)),
                "missing fault or boundary",
            )
    check(checks == 32 and plans["top"] == plans["all"], "top ten or boundary mismatch")
    data = {}
    for (name, engine, fan), rows in groups.items():
        data.setdefault(name, {})[engine + str(fan)] = cell(rows)
    return dict(
        timed=sum(map(len, groups.values())), checks=checks, peaks=peaks, cases=data
    )


if __name__ == "__main__":
    data = summary()
    check(
        data == json.loads(DASHBOARD.read_bytes())["reducers"],
        "unverified chart values",
    )
    print(
        data["timed"],
        "paired indexed answers and",
        data["checks"],
        "extra checks passed, no storage writes",
    )
