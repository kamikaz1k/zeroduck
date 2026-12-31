"""Audit S18 disk experiments offline before displaying any comparison.

The byte counters measure different things. Linux block I/O, object
operations, application payloads and temporary SQL bytes do not add up.
Only the read-only local mirror is in scope. No remote results are implied.
"""

import gzip
import json
from statistics import median

from evidence import (
    DASHBOARD,
    FINGERPRINTS,
    HERE,
    MIB,
    RESULT,
    check,
    digest,
    encode,
    hexword,
    integer,
)
from direct_evidence import host_range, inspect_nodes
from external_matrix import DISK, LARGE, RESULT as RESULT_MIB, SUITES, WIDTH
from peer_spill import BLOCK, External, PAD
from relation_ops import Shape
from round_evidence import bounds, interfaces, network, owners, selected
from round_matrix import ENGINES, TIMEOUT


ORACLE = {
    "large": "18c4ff11c32440eea8a2c9a3f81afa9f192ee582046307a5e321e3e9504f2f7f",
    "cross": "d43227b227118fcb99676bfb30393ad6e39721dc0e037663ebcdf836a899fdac",
    "selective": "d8d0e467d264d6d985c5c9b38f54baa6a4b836bc7c70f6a35243620777332279",
    "smoke": "875985ca063774883e9328b6b8eb7f80fc551c06941afba39c25910057188012",
    "window": "c37fa850121b35001318501ec2a7cfb36f14efdd9b1f35def0c32fba87fc1059",
}
CAP = DISK // 6 * MIB - PAD


def meter(r):
    disk = r["block_io"]
    check(len(disk) == 5, "missing slot I/O")
    for row in disk:
        check(
            set(row) == {"read", "written"} and all(integer(v) % 512 == 0 for v in row.values()),
            "invalid block I/O",
        )
    x = r["exchange"]
    return dict(
        read=sum(row["read"] for row in disk),
        written=sum(row["written"] for row in disk),
        coordinator=disk[-1]["written"],
        temporary=x.get("disk_retained_written", 0),
        held=x.get("peak_retained", 0),
        ownerOutput=x["rank_bytes"],
        blocks=r["delivered"]["blocks"],
        largestBlock=r["delivered"]["peak"],
        objectPuts=sum(v["put"] for v in r["traffic"].values()),
        objectWritten=sum(v["tx"] for v in r["traffic"].values()),
    )


def validate_spill(r, c):
    x = r["exchange"]
    enabled = not r["name"].endswith("-default")
    check(r["settings"]["disk"] == (DISK if enabled else 0), "wrong disk request")
    check(
        r["delivered"]
        == dict(
            size=r["answer"]["bytes"],
            sha=r["answer"]["sha"],
            blocks=(r["answer"]["bytes"] + BLOCK - 1) // BLOCK,
            peak=min(r["answer"]["bytes"], BLOCK),
        ),
        "missing, repeated or truncated delivery",
    )
    if not enabled:
        check(
            "external" not in r
            and not (
                {"spill_mib", "run_limit", "peak_retained", "disk_retained_written"} & x.keys()
            ),
            "expected memory path",
        )
        return None
    check(
        r["external"] == External.sha
        and x["spill_mib"] == DISK
        and x["sql_scratch_mib"] == 2 * (DISK // 6)
        and x["run_limit"] == CAP,
        "different disk contract",
    )
    check(
        x.get("peak_retained", 0) <= CAP
        and x.get("peak_retained", 0) <= x.get("disk_retained_written", 0),
        "temporary file cap",
    )
    if x.get("folds", 0):
        check(
            x.get("disk_retained_written", 0) > 0 and x.get("peak_retained", 0) > 0,
            "missing disk use",
        )
    if r["engine"] == "zero":
        if not Shape(**r["binding"]).join:
            check(
                all(
                    o["stats"]["streamed"] is True and o["stats"]["spool"] == 0
                    for o in x["owners"]
                ),
                "extra final regrouping",
            )
        check(
            r["stats"]["written"] > 0 and x.get("fold_written", 0) >= x.get("fold_combined", 0),
            "missing input spool",
        )
    return CAP


def inspect(a, study):
    check(a["suite"] == study, "wrong experiment")
    cases = SUITES[study]
    ref = a["oracle"]
    check(
        ref["version"] == "2.0.1"
        and digest(encode(ref)) == ORACLE[study]
        and set(ref["answers"]) == set(cases),
        "oracle or fixture changed",
    )
    nodes = a["nodes"]
    inspect_nodes(nodes, "mirror")
    check(
        nodes["spill_mib"] == DISK
        and nodes["peer_control"] == digest((HERE / "peer_control.py").read_bytes()),
        "deployment or map control drift",
    )
    hexword(nodes["spill_volumes"])
    samples = nodes["memory_samples"]
    check(len(samples) == 5, "wrong number of memory probes")
    for sample in samples:
        check(
            set(sample) == {"samples", "anon", "file", "dirty", "shmem"}
            and integer(sample["samples"]) > 0,
            "missing cgroup probe",
        )
        for k in ("anon", "file", "dirty", "shmem"):
            integer(sample[k], 0, 256 * MIB)
    host_range(a["rows"])
    if "pause_seconds" in nodes:
        pauses = nodes["pause_seconds"]
        check(
            len(pauses) == len(a["rows"])
            and pauses[0] == 0
            and all(integer(n, 10, 70) % 5 == 0 for n in pauses[1:]),
            "missing host guard interval",
        )
    sequence = [
        (name, e, rep)
        for rep in range(max(c.repeats for c in cases.values()))
        for step, (name, c) in enumerate(cases.items())
        if rep < c.repeats
        for e in ENGINES[:: 1 if (step + rep) % 2 == 0 else -1]
    ]
    check(
        [(r["name"], r["engine"], r["rep"]) for r in a["rows"]] == sequence,
        "missing, shuffled or extra executions",
    )
    seen, plans = set(), {}
    trials = {name: {e: [] for e in ENGINES} for name in cases}
    for r in a["rows"]:
        name, e = r["name"], r["engine"]
        c = cases[name]
        check(
            r["worker"] == FINGERPRINTS[e]
            and r["answer"] == ref["answers"][name]
            and r["gather"]["rc"] == 0
            and 0 < r["ns"] < TIMEOUT * 10**9
            and 0 < r["driver_kib"] <= 256 * 1024,
            "wrong SQL, image, result or process bounds",
        )
        cap = validate_spill(r, c)
        bounds("spill", c, r, dict(ref["pins"]), result_mib=RESULT_MIB if cap else 64)
        check(r["settings"]["pins"] == [ref["pins"][n] for n in c.sources], "wrong input pin")
        selected(
            "spill",
            c,
            r,
            ref["sources"],
            plans,
            disk_cap=cap,
            scratch_mib=2 * (DISK // 6) if cap else 48,
        )
        scope = owners(c, r, seen, disk_cap=cap)
        cost = network(c, r, scope)
        cost.update(interfaces(r["interfaces"], cost))
        x = r["exchange"]
        cost.update(meter(r))
        check(cost["objectPuts"] == cost["objectWritten"] == 0, "unexpected object write")
        if c.src == str(LARGE):
            if c.op == 1:
                check(r["answer"]["preview"] == f"{WIDTH * LARGE + 1}\n", "wrong distinct count")
            elif c.op == 2:
                check(
                    r["answer"]["rows"] == WIDTH * LARGE + 2 and r["answer"]["bytes"] > 64 * MIB,
                    "ordered result too small",
                )
                check(
                    min(o["rows"] for o in x["owners"]) >= 10_000_000,
                    "not ten million keys per owner",
                )
            check(cost["written"] > 0, "missing large block I/O")
        trials[name][e].append(
            dict(
                tasks=r["tasks"],
                folds=x.get("folds", 0),
                peak=x["peak_window"],
                ms=r["ns"] / 1e6,
                **cost,
            )
        )
    for akey, bkey in (
        ("cells-default", "cells-disk"),
        ("keys-default", "keys-disk"),
        ("small-disk", "retry-disk"),
        ("small-disk", "loss-disk"),
    ):
        if akey in cases:
            check(
                plans[akey] == plans[bkey] and ref["answers"][akey] == ref["answers"][bkey],
                "different read or reference",
            )
    return {
        name: dict(
            sql=cases[name].query.sql,
            reps=cases[name].repeats,
            window=cases[name].window,
            rows=ref["answers"][name]["rows"],
            bytes=ref["answers"][name]["bytes"],
            study=study,
            **{e: {k: median(t[k] for t in rows) for k in rows[0]} for e, rows in pair.items()},
        )
        for name, pair in trials.items()
    }


def read(study):
    with gzip.open(RESULT / ("spill-" + study + ".json.gz")) as fh:
        return json.load(fh)


def pilots(rows):
    """Keep unpaired development counters out of all timing summaries."""
    previous = json.loads((RESULT / "spill-pilots.json").read_bytes())["rows"]
    check([p["variant"] for p in previous] == ["regroup", "sorted"], "pilot versions")
    count = [r for r in rows if r["name"] == "big-ndv" and r["engine"] == "zero"]
    for r in count:
        x = r["exchange"]
        for p in previous:
            check(
                hexword(p["image"]) != External.sha
                and p["input"] == r["inputs"][0]["plan_sha"]
                and p["answer"] == r["answer"]["sha"]
                and p["storage"] == r["data_bytes"] + r["index_bytes"]
                and p["tasks"] == r["tasks"]
                and p["folds"] == x["folds"]
                and p["savedRuns"] == x["disk_retained_written"]
                and p["finalCounts"] == 16 * (WIDTH * LARGE + 1) + 48 * x["fan"],
                "pilot on different workload",
            )
        ordered = previous[1]
        check(
            ordered["earlyOperatorBytes"] == x["fold_written"]
            and ordered["finalOperatorBytes"] == r["stats"]["written"]
            and all(o["stats"]["spool"] == 0 for o in x["owners"]),
            "unexpected staging",
        )


def summary():
    check(set(SUITES) == set(ORACLE), "missing study")
    cases = {}
    sources = {}
    pins = {}
    count = 0
    for study in SUITES:
        data = read(study)
        cases.update(inspect(data, study))
        if study == "large":
            pilots(data["rows"])
        for key, source in data["oracle"]["sources"].items():
            check(
                sources.setdefault(key, source) == source
                and pins.setdefault(key, data["oracle"]["pins"][key])
                == data["oracle"]["pins"][key],
                "input changed between trials",
            )
        count += len(data["rows"])
    check(count == 92 and len(cases) == 16, "coverage changed")
    check(
        sources["80"]["rows"] == LARGE * (WIDTH + 3) and sources["80"]["files"] == 80,
        "wrong stress fixture",
    )
    check(
        sources["cells-45"]["files"] == 45 and sources["cells-45"]["rows"] == 1347714137,
        "wrong physical selective dataset",
    )
    main, normal = cases["big-ndv"], cases["normal-ndv"]
    check(main["sql"] == normal["sql"] and main["bytes"] == normal["bytes"], "different SQL")
    for engine in ENGINES:
        check(
            main[engine]["folds"] == 9
            and normal[engine]["folds"] == 0
            and all(
                main[engine][k] == normal[engine][k]
                for k in ("dataReceived", "indexReceived", "gets", "tasks")
            ),
            "different indexed reads or fold counts",
        )
    return dict(
        cases=cases,
        total=count,
        diskMiB=DISK,
        block=BLOCK,
        ramMiB=256,
        workers=4,
        slotCount=5,
        input=sources["80"]["size"],
        inputRows=sources["80"]["rows"],
        keys=LARGE * WIDTH + 1,
        cells=sources["cells-45"]["size"],
    )


if __name__ == "__main__":
    s = summary()
    check(json.loads(DASHBOARD.read_bytes())["spill"] == s, "stale disk section")
    print(s["total"], "complete answers on", len(s["cases"]), "scenarios. No object writes.")
