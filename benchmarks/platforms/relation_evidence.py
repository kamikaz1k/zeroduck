"""Offline S18 audit from immutable reference digests and peer receipts."""

import gzip
import json
from collections import Counter, defaultdict
from itertools import product

from direct_evidence import inspect_nodes
from evidence import (
    DASHBOARD,
    FINGERPRINTS,
    MIB,
    RESULT,
    check,
    digest,
    encode,
    hexword,
    integer,
)
from exchange_evidence import cell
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
from relation_ops import ORDERED_SHA
from route_wire import MAX_OWNER, MAX_RANK, MAX_TX

# Freeze the original study. The current operator accepts more SQL shapes.
FIRST_KERNEL = "53eb0659331cdce6a6cf357c8e9dcc50d2e1accd0b3809eb4404d9ca834c180a"
MAX_TASKS = 1024  # historical one-round archive only

# Hash the independent DuckDB results AND the file lists and source counts.
# Computed before the timed runs. Random deployment ids do not enter these.
ORACLES = {
    "emulator": "d75b1ba65d9292dd99f59d9e18f171450fc2ac31c48da776641a56805ad45908",
    "mirror": "b5b851fcb9281f9f3040e4589a725b5bfde546f32cb36badc87032c76c3ecf0f",
}
FILES = {
    "pin1": 12,
    "pin2": 12,
    "million": 16,
    "cells-81": 81,
    "cells-45": 45,
    "skew": 32,
}


def settings(common, q, groups, pins):
    check(
        common["sql"] == q.sql and common["codec"] == "zlib1",
        "different SQL or wire codec",
    )
    check(
        common["pool"]
        == dict(
            attempts=3,
            batch_files=2 if q.src in ("cells-45", "cells-81", "skew") else 1,
            exchange_mib=512,
            partial_mib=8,
            readers=4,
        ),
        "changed worker limits",
    )
    check(
        common["options"]
        == dict(
            cache_pages=8,
            data_cache_mib=0,
            data_mib=1024,
            frame=8,
            groups=groups,
            index_gets=256,
            index_mib=16,
            index_window=4,
            prefetch_files=False,
            reads=512,
            result_mib=64,
            scan=False,
            scratch_mib=48,
            stage_mib=4096,
            workers=6,
        ),
        "changed read limits",
    )
    pin = hexword(common["snapshot"])
    check(pins.setdefault(q.src, pin) == pin, "snapshot changed")
    check(bool(q.other) == ("right_snapshot" in common), "right pin declaration")
    if q.other:
        right = hexword(common["right_snapshot"])
        check(pins.setdefault(q.other, right) == right, "right snapshot changed")


def owner_audit(r, q):
    x = r["exchange"]
    fan = r["fan"]
    owners = x["owners"]
    extra = int(r["fault"] == "owner")
    check(
        len(owners) == x["fan"] == fan
        and x["owner_rounds"] == 1 + extra
        and x["owner_attempts"] == fan + extra,
        "lost or repeated owner",
    )
    check(
        len({hexword(o["scope"]) for o in owners}) == 1
        and len({hexword(o["request"]) for o in owners}) == fan,
        "wrong session or request",
    )
    check(
        x["peer_reserved"] == x["peer_bytes"] + x["peer_requests"]
        and x["peer_reserved"] + x["owner_wire"] <= x["charged"] <= MAX_TX
        and x["owner_wire"] <= x["owner_reply_bytes"] <= r["rpc"]["response_bytes"]
        and x["rank_bytes"] == sum(o["part"]["size"] for o in owners) <= MAX_RANK,
        "exchange accounting",
    )
    check(not x.get("uncertain_calls"), "unknown transport cost")
    for i, o in enumerate(owners):
        moved = extra * int(i == 0)
        check(
            o["slot"] == i + moved
            and o["owner"] == i
            and o["attempt"] == 1 + moved
            and o["tasks"] == o["stats"]["consumed"] == r["tasks"]
            and o["usage"]["rc"] == 0,
            "unaccepted owner or incomplete input",
        )
        integer(o["stats"]["spool"], 0, MAX_OWNER)
        integer(o["part"]["size"], 0, MAX_OWNER)
        for key in ("sha", "hash"):
            hexword(o["part"][key])
        if q.op in (1, 5, 7):
            check(o["rows"] == 1, "one scalar per partition")
        if q.k:
            integer(o["rows"], 0, q.k)
    if not extra:
        for key in ("peer_bytes", "peer_requests", "local_bytes", "transfers"):
            check(
                x[key] == sum(o["transfers"][key] for o in owners),
                "missing peer transfer",
            )
        check(
            x["owner_wire"] == sum(o["part"]["wire"] for o in owners), "missing reply"
        )
    check(x["candidates"] == sum(o["rows"] for o in owners), "missing rows")
    if r["name"] == "order":
        check(x["candidates"] == 20 * fan, "premature global limit")
    if r["name"] in ("unique", "skew-list"):
        check(x["candidates"] == r["answer"]["rows"], "missing unique outputs")


def audit_row(r, q, ref, groups, plans, pins):
    n, e, fan = r["name"], r["engine"], r["fan"]
    check(
        e in ENGINES
        and fan in FANS
        and r["worker"] == FINGERPRINTS[e]
        and r["answer"] == ref,
        "wrong native image or complete result",
    )
    check(
        r["binding"] == q.binding
        and r["inventory"] == FILES[q.src]
        and r["readers"] == 4
        and not r["scan"]
        and r["handoff"] == "direct",
        "operator or fleet changed",
    )
    sides = r["inputs"]
    shared = q.op in (4, 5) and q.a == q.b
    check(
        r["kernel"] == FIRST_KERNEL and r["ordered"] == ORDERED_SHA, "operator changed"
    )
    check(
        r["shared_input"] == shared
        and len(sides) == 1 + int(q.op in (4, 5, 6, 7) and not shared),
        "wrong number of inputs",
    )
    sources = q.sources if q.other else (q.src,) * len(sides)
    check(r["input_pins"] == [pins[s] for s in sources], "misbound input")
    for k in (
        "index_gets",
        "index_bytes",
        "data_gets",
        "data_bytes",
        "charged_gets",
        "charged_bytes",
        "retries",
        "tasks",
        "groups",
        "files",
        "partial_bytes",
        "worker_cpu_us",
        "selection_ns",
        "launched",
        "waves_ns",
    ):
        check(r[k] == sum(integer(s[k]) for s in sides), "incorrect combined counter")
    check(
        r["plan_sha"] == digest(encode([hexword(s["plan_sha"]) for s in sides])),
        "selection digest",
    )
    for i, side in enumerate(sides):
        check(
            side["retries"] == int(r["fault"] == ("map" if i == 0 else "right-map")),
            "wrong retry side",
        )
        check(
            "answer" not in side
            and side["inventory"] == FILES[sources[i]]
            and side["planner"]["rc"] == 0
            and side["restored"] == 0
            and side["launched"] == side["tasks"] + side["retries"]
            and side["charged_bytes"] >= side["data_bytes"]
            and side["charged_gets"] >= side["data_gets"]
            and side["peak_tasks"] <= 4
            and side["index_bytes"] <= 16 * MIB // len(sides)
            and side["charged_bytes"] <= 1024 * MIB // len(sides)
            and side["index_gets"] <= 256 // len(sides)
            and side["charged_gets"] <= 512 // len(sides)
            and side["partial_bytes"] <= MAX_TX // len(sides),
            "per-side limits",
        )
    projection = [
        r[k]
        for k in (
            "plan_sha",
            "tasks",
            "groups",
            "files",
            "data_bytes",
            "data_gets",
            "index_bytes",
            "index_gets",
        )
    ]
    check(projection == plans.setdefault(n, projection), "different projections")
    check(
        r["tasks"] == r["stats"]["consumed"] <= MAX_TASKS
        and r["launched"] == r["tasks"] + r["retries"]
        and r["retries"] == int(r["fault"] in ("map", "right-map")),
        "task or retry accounting",
    )
    for k in ("ns", "driver_kib", "prepare_ns"):
        integer(r[k], 1)
    check(
        r["ns"]
        >= r["prepare_ns"]
        + r["waves_ns"]
        + r["exchange"]["reduce_ns"]
        + r["exchange"]["rank_ns"]
        and r["gather"]["rc"] == 0,
        "incomplete timing",
    )
    rpc = r["rpc"]
    check(
        rpc["calls"] == r["launched"] + fan + 4 + int(r["fault"] == "owner")
        and rpc["peak_calls"] <= 4
        and rpc["instances"] <= 4
        and rpc["request_bytes"] >= sum(s["request_bytes"] for s in sides)
        and rpc.get("accepted_reads", 0) == r["charged_gets"],
        "unaccounted worker calls",
    )
    traffic = r["traffic"]
    check(
        set(traffic) <= {"index", "data"}
        and all(
            v["tx"] == v["put"] == v["failed"] == v["missing"] == v["retries"] == 0
            for v in traffic.values()
        ),
        "unexpected object operation",
    )
    for kind, key in (("index", "index"), ("data", "charged")):
        check(
            traffic.get(kind, {}).get("rx", 0) == r[key + "_bytes"]
            and traffic.get(kind, {}).get("get", 0) == r[key + "_gets"],
            "omitted object requests",
        )
    if e == "zero":
        for side in sides:
            if side["tasks"]:
                integer(side["worker_scratch"], 0, 48 * MIB)
            else:
                check(side["worker_scratch"] is None, "worker on empty plan")
        check(
            integer(r["stats"]["peak_scratch"]) <= 48 * MIB
            and r["stats"]["peak_keys"] <= groups,
            "spill cap",
        )
        if groups == 8 or q.src in ("million", "skew"):
            check(r["stats"]["runs"] > 0, "missing forced spill")
    owner_audit(r, q)


def verify(a, target, plans, pins, sessions, groups, *, limited=False):
    repeats = LINK_REPEATS if limited else REPEATS
    check(not limited or target == "mirror", "wrong storage simulation")
    check(
        a["target"] == target
        and a["count"] == repeats
        and a["oracle"]["version"] == "2.0.1"
        and digest(encode(a["oracle"])) == ORACLES[target],
        "changed SQL oracle or file multiset",
    )
    inspect_nodes(
        a["nodes"],
        target,
        LINK_DELAY_MS if limited else 0,
        LINK_MIB_S if limited else 0,
    )
    matrix = {**TIMED[target], **EXTRA[target]}
    budgets = {name: budget for name, _, budget in checks(target)}
    check(
        set(a["shared"]) == set(matrix) == set(a["oracle"]["answers"]), "missing query"
    )
    for name, q in matrix.items():
        settings(a["shared"][name], q, budgets.get(name, 8192), pins)
    check(
        Counter((r["name"], r["fan"], r["engine"], r["rep"]) for r in a["rows"])
        == Counter(product(TIMED[target], FANS, ENGINES, range(1, repeats + 1)))
        and all(r["fault"] is None for r in a["rows"]),
        "incomplete timing matrix",
    )
    check(
        Counter((r["name"], r["fault"], r["fan"], r["engine"]) for r in a["checks"])
        == Counter(
            (n, fault, f, e)
            for n, fault, _ in checks(target)
            for f, e in product(FANS, ENGINES)
        )
        and all(r["rep"] == -1 for r in a["checks"]),
        "incomplete control matrix",
    )
    for row in a["rows"] + a["checks"]:
        n = row["name"]
        audit_row(
            row, matrix[n], a["oracle"]["answers"][n], budgets.get(n, 8192), plans, pins
        )
        scope = row["exchange"]["owners"][0]["scope"]
        check(scope not in sessions, "reused session or timing sample")
        sessions.add(scope)
        if limited:
            storage = row["index_bytes"] + row["charged_bytes"]
            check(
                row["ns"] * LINK_MIB_S * MIB >= storage * 10**9
                and (not storage or row["ns"] >= LINK_DELAY_MS * 10**6),
                "faster than simulated storage",
            )
        if row["rep"] > 0:
            groups[n, row["engine"], row["fan"]].append(row)
    return len(a["checks"])


def first_run(groups):
    """Keep the single-table baseline visible without pooling the two builds."""
    hashes = {
        "emulator": "b0f47837c8285463a8f577ca12866a1fb6a134795abe840caf5fdd3c771b4022",
        "mirror": "bdf04d6be314cb47d3d363ab46f74c02e8710fb813d76b954108d4670a1bba03",
    }
    original = defaultdict(list)
    for target, h in hashes.items():
        raw = (RESULT / f"relations-first-{target}.json.gz").read_bytes()
        check(digest(raw) == h, "single-table baseline changed")
        a = json.loads(gzip.decompress(raw))
        inspect_nodes(a["nodes"], target)
        for r in a["rows"]:
            n = r["name"]
            key = n, r["engine"], r["fan"]
            latest = groups[key][0]
            check(
                r["answer"] == a["oracle"]["answers"][n] == latest["answer"]
                and r["plan_sha"] == latest["plan_sha"]
                and r["data_bytes"] == latest["data_bytes"]
                and r["index_bytes"] == latest["index_bytes"],
                "earlier projection changed",
            )
            original[key].append(r)
    check(
        len(original) == 36 and all(len(v) == 20 for v in original.values()),
        "missing baseline samples",
    )
    out = {}
    for (n, engine, fan), rows in original.items():
        if fan == 4:
            out.setdefault(n, {})[engine] = cell(rows)["p50"]
    return out


def link_run(folder, plans, pins, sessions):
    """Reuse the unthrottled run's pins, selections and complete-answer oracle."""
    data = json.loads(
        gzip.decompress((folder / "relations-shared.json.gz").read_bytes())
    )
    groups = defaultdict(list)
    controls = verify(data, "mirror", plans, pins, sessions, groups, limited=True)
    check(controls == 28 and len(data["rows"]) == 100, "missing shared-link samples")
    cases = {}
    for (name, engine, fan), rows in groups.items():
        detail = cell(rows)
        check(detail["p95"] is None, "no p95 for five samples")
        cases.setdefault(name, {})[engine + str(fan)] = detail
    return dict(
        timed=len(data["rows"]),
        checks=controls,
        cases=cases,
        repeats=LINK_REPEATS,
        peaks=data["nodes"]["peak_kib"],
        delay=LINK_DELAY_MS,
        rate=LINK_MIB_S,
    )


def summary(folder=RESULT):
    groups = defaultdict(list)
    plans = {}
    peaks = {}
    pins = {}
    sessions = set()
    other = 0
    for target in TIMED:
        a = json.loads(
            gzip.decompress((folder / f"relations-{target}.json.gz").read_bytes())
        )
        other += verify(a, target, plans, pins, sessions, groups)
        peaks[target] = a["nodes"]["peak_kib"]
    check(
        len(set(pins.values())) == len(FILES) and set(pins) == set(FILES),
        "wrong snapshot identities",
    )
    check(
        plans["ndv"] == plans["order"] == plans["unique"] == plans["pair"]
        and plans["skew"] == plans["skew-list"]
        and plans["old"][2] == plans["new"][2] == 40
        and plans["new"] == plans["rejoin"]
        and plans["no-selection"][4] == plans["both-empty"][4] == 0,
        "selection or identical-input reuse changed",
    )
    check(len(sessions) == 1008 and other == 128, "incomplete coverage")
    results = {}
    for (name, engine, fan), rows in groups.items():
        detail = cell(rows)
        row = rows[0]
        detail.update(
            data=row["data_bytes"],
            index=row["index_bytes"],
            groups=row["groups"],
            runs=max(r["stats"].get("runs", 0) for r in rows)
            if engine == "zero"
            else None,
            spool=max(
                o["stats"]["spool"] for r in rows for o in r["exchange"]["owners"]
            ),
        )
        results.setdefault(name, {})[engine + str(fan)] = detail
    return dict(
        timed=len(sessions) - other,
        checks=other,
        repeats=REPEATS,
        peaks=peaks,
        first=first_run(groups),
        cases=results,
        shared=link_run(folder, plans, pins, sessions),
        queries={k: q.sql for v in TIMED.values() for k, q in v.items()},
        emptyJoin=dict(
            groups=plans["overlap"][2],
            parquet=plans["overlap"][4],
            index=plans["overlap"][6],
            gets=plans["overlap"][5] + plans["overlap"][7],
        ),
    )


if __name__ == "__main__":
    data = summary()
    check(
        data == json.loads(DASHBOARD.read_bytes())["relations"],
        "changed operator dashboard",
    )
    print(
        data["timed"],
        "matched timings and",
        data["checks"],
        "edge/attempt checks plus",
        data["shared"]["timed"],
        "shared-link timings and",
        data["shared"]["checks"],
        "controls, local indexed reads only",
    )
