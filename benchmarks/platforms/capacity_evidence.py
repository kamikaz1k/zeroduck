"""Offline verification of the private-mirror resize, packing and loss experiments.

Each receipt includes independent range and interface counters. This checks
a bounded local experiment. It does not qualify an actual cloud deployment.
"""

import argparse
import gzip
import json
from math import ceil
from pathlib import Path
from statistics import median

from evidence import (
    DASHBOARD,
    FINGERPRINTS,
    MIB,
    RESULT,
    ROOT,
    check,
    digest,
    encode,
    hexword,
    integer,
)
from capacity_host import permits
from round_evidence import ROUTES, interfaces, owners
from round_matrix import OPTIONS, TIMEOUT, Trial

SMALL = ("files-2", "files-4", "files-8", "auto")
SCHEDULE = {
    "burst": (20, ("one", "four", "warm")),
    "cold": (2, ("cold", "active", "merge", "late")),
    "small": (20, SMALL),
    "wide": (20, SMALL),
    "cells": (20, SMALL),
    "retry": (3, ("baseline", "tracking", "loss")),
}
PHYSICAL = {
    257: (514, 173214, "7165469a48fd3963fcac8e60e6328e4638dc18d24318d327f0e139a838655094"),
    641: (1282, 432030, "9847fadc4c73d5f926ee4fe812b17f83fd5b35c41bd2487a76a38193403dd798"),
    4097: (8194, 2761374, "c39acce86d34913216f8a9c14d0c2661dc3960114e0eed01d39a5c9c29eaecd3"),
    80: (20971760, 84147352, "47e875b99998ff91d38f04971dd9b4dd8f9dff074fd02a6e85f11bae17176833"),
    45: (
        1347714137,
        3603055378,
        "8620f4f02cc8abfc482d33a17f49713dfccc3206d17c76da4e475096e4d5fae2",
    ),
}
FILES = dict(burst=257, cold=257, small=641, wide=80, cells=45, retry=4097)
LABELS = {
    "one": "One ready",
    "four": "Four ready",
    "warm": "1 → 4 → 1",
    "cold": "At fold",
    "merge": "Final merge",
    "active": "Mid-read",
    "late": "Late join",
    "auto": "Automatic",
    "files-2": "2 files",
    "files-4": "4 files",
    "files-8": "8 files",
    "baseline": "Off",
    "tracking": "Enabled",
    "loss": "Worker lost",
}
ENGINES = ("zero", "duckdb")
DEADLINES = {
    "burst": 2000,
    "cold": 5000,
    "small": 3000,
    "wide": 3000,
    "cells": 3000,
    "retry": 20000,
}


def control(suite, name):
    n = FILES[suite]
    stage = {"burst": 64, "cold": dict(merge=128, late=48).get(name, 64), "small": 128}.get(
        suite, 256
    )
    batch = 8 if name == "auto" else int(name[-1]) if name.startswith("files-") else 4
    return Trial(
        "cells-45" if n == 45 else str(n),
        op=17 if n == 80 else 1,
        key=2085 if n == 45 else 7,
        fan=1,
        window=stage,
        batch=batch,
    )


def reference(suite):
    n = FILES[suite]
    rows, size, h = PHYSICAL[n]
    answer = str(40 if n == 45 else n) + "\n"
    return (
        dict(files=n, rows=rows, size=size, manifest=h),
        dict(rows=1, bytes=len(answer), sha=digest(answer.encode()), preview=answer),
    )


def order(suite):
    count, names = SCHEDULE[suite]
    for rep in range(count):
        i = rep % len(names)
        for name in names[i:] + names[:i]:
            for e in ENGINES[:: (-1 if (rep + names.index(name)) % 2 else 1)]:
                yield rep, name, e


def schedule(suite, name, r):
    x = r["exchange"]
    s = r["exercise"]
    log = r["observed"]["transitions"]
    check(
        len(log) >= 3
        and log[0]["phase"] == "opening"
        and log[-1]["phase"] == "closed"
        and not log[-1]["held"]
        and not log[-1]["inflight"]
        and not log[-1]["ready"]
        and log[-1]["completed"] == r["tasks"]
        and log[-1]["read_bytes"] == r["charged_bytes"],
        "incomplete admission history",
    )
    check(
        s["cold"] == (suite == "cold")
        and s["initial"] == (1 if suite == "cold" or name in ("one", "warm") else 4),
        "wrong initial deployment",
    )
    check(
        all(
            a["elapsed_ns"] <= b["elapsed_ns"]
            and a["completed"] <= b["completed"]
            and a["revision"] <= b["revision"]
            for a, b in zip(log, log[1:])
        ),
        "regressed membership",
    )
    for row in log:
        for key in ("ready", "inflight", "held", "draining"):
            check(
                sorted(set(row[key])) == row[key] and set(row[key]) <= set(range(4)), "unknown slot"
            )
        check(
            not set(row["ready"]) & set(row["draining"]) and row["runnable"] <= 4,
            "draining reader got new work",
        )
    peak = 1 if name == "one" else 4
    check(
        x["peak_resident"] == x["peak_readers"] == x["admissions"] == peak
        and x["max_queue"] <= 4
        and x["max_wait_ns"] <= r["ns"]
        and x["map_busy_ns"] <= x["slot_ns"] <= 4 * r["ns"]
        and x["scheduled_bytes"] == r["charged_bytes"],
        "capacity or shared byte meter",
    )
    cost = r["deployment"]
    check(
        r["ns"] <= cost["query_ns"] <= TIMEOUT * 10**9 and cost["worker_ns"] >= cost["query_ns"],
        "deployment time",
    )
    if suite == "cold" or name == "warm":
        check(
            x["withdrawn"] == x["drained"] == 3
            and x["held_on_withdrawal"] == 3
            and all(x[f"slot_{i}_maps"] >= 1 for i in range(4))
            and s["grow"] == (52 if name == "late" else 1)
            and s["withdraw"] == (56 if name == "active" else 64)
            and s["retire"]
            == dict(merge="merging", late="merging", active="reading").get(name, "folding"),
            "unverified transition",
        )
        check(
            any(len(t["ready"]) == 4 for t in log)
            and any(
                t["phase"] == s["retire"]
                and t["completed"] >= s["withdraw"]
                and {1, 2, 3} <= set(t["held"])
                for t in log
            ),
            "retirement not exercised",
        )
        if name == "late":
            check(
                any(t["round"] and t["ready"] == [0] for t in log),
                "new reader did not enter a later round",
            )
        if name == "active":
            check(x["active_on_withdrawal"] == 3, "no outstanding leases")
        if name == "warm" or name in ("active", "cold"):
            check(
                any(t["phase"] == "released" and t["ready"] == [0] for t in log),
                "no return to one reader",
            )
    if suite == "cold":
        admitted = next(r["completed"] for r in log if len(r["ready"]) == 4)
        check(
            cost["join_at"] == admitted
            and s["grow"] <= admitted <= 52
            and cost["polls"] == 1 + ceil((admitted - s["grow"]) / 4)
            and 0 <= cost["barrier_ns"] <= x["max_wait_ns"]
            and (admitted == 52 or not cost["barrier_ns"])
            and x["slot_ns"] <= cost["query_ns"] + 3 * (cost["stop_ns"] - cost["admitted_ns"]),
            "startup incorrectly counted as available capacity",
        )
        check(
            s["slow_ms"] == 300
            and len(cost["boot_ns"]) == len(cost["stopped_ns"]) == 3
            and 0 < cost["start_ns"] < cost["admitted_ns"] < cost["stop_ns"] <= cost["query_ns"]
            and min(cost["boot_ns"]) >= 300000000
            and min(cost["stopped_ns"]) > cost["stop_ns"]
            and r["observed"]["pipe_bytes"] > 0,
            "missing launch or stop",
        )
    elif name != "loss":
        check(
            cost["worker_ns"] == 4 * cost["query_ns"] and r["observed"]["pipe_bytes"] == 0,
            "warm standby time omitted",
        )
    check(
        x["folded_tasks"] + x["final_window"] == r["tasks"]
        if x.get("folds")
        else x["final_window"] == r["tasks"],
        "wrong barrier coverage",
    )
    check(sum(x.get(f"slot_{i}_maps", 0) for i in range(4)) == r["launched"], "unassigned task")
    if suite == "retry":
        check(
            x["spill_mib"] == 192
            and x["folds"] == 4
            and x["folded_tasks"] == 1024
            and x["disk_retained_written"] > 0
            and x["peak_retained"] <= x["disk_retained_written"],
            "missing retained local runs",
        )
        check(
            (0 < x.get("peak_retry_bytes", 0) <= 8 * MIB) == (name != "baseline"),
            "retry descriptors",
        )
        if name == "loss":
            check(
                x["lost_readers"] == 1
                and x["recreated_tasks"] == 64
                and x["recreated_gets"] == 256
                and s["loss"] == 1024
                and x["slot_3_maps"] == 256
                and cost["loss_ns"] > 0
                and cost["worker_ns"] == 3 * cost["query_ns"] + cost["loss_ns"],
                "replay extent",
            )
    else:
        check(
            "spill_mib" not in x and "peak_retry_bytes" not in x, "unexpected local recovery state"
        )


def transfers(suite, name, r):
    x, tx, rpc = r["exchange"], r["traffic"], r["rpc"]
    check(
        set(tx) == {"index", "data"} and "replay" not in r and not x.get("uncertain_calls"),
        "unexpected storage path",
    )
    for k, v in tx.items():
        check(
            all(v[i] == 0 for i in ("put", "tx", "missing", "conflicts", "retries", "failed"))
            and r["storage"]["totals"][k] == {"gets": v["get"], "size": v["rx"]},
            "unexpected storage operation",
        )
    check(
        (tx["data"]["get"], tx["data"]["rx"]) == (r["charged_gets"], r["charged_bytes"])
        and (tx["index"]["get"], tx["index"]["rx"]) == (r["index_gets"], r["index_bytes"])
        and r["charged_gets"] == r["data_gets"] + x.get("recreated_gets", 0)
        and r["charged_bytes"] == r["data_bytes"] + x.get("recreated_bytes", 0)
        and rpc["accepted_reads"] == r["charged_gets"]
        and x["range_opens"] == r["launched"],
        "unattributed storage cost",
    )
    original = r["index_gets"] + r["data_gets"]
    if suite in ("burst", "cold", "retry"):
        check(original == (4365 if suite == "retry" else 265), "original request count")
    if suite == "cells":
        check(
            original == 46 and r["data_bytes"] == 101013714 and r["index_bytes"] == 223021,
            "unexpected large projection",
        )
    # Admission and cleanup can contact four processes, but only map
    # receipts identify *busy* readers. The 23-file, eight-file mode has
    # three tasks. Its fourth worker is still billed for standby.
    mapped = sum(x.get(f"slot_{i}_maps", 0) > 0 for i in range(4))
    check(
        1 <= rpc["peak_calls"] <= x["peak_readers"]
        and rpc["instances"] == mapped == min(x["peak_readers"], r["tasks"]),
        "map receipts do not cover the active readers",
    )
    for way in ("request", "response"):
        n = sum(integer(x.get(f"{key}_{way}s", 0)) for key in (*ROUTES, "join"))
        check(n == integer(rpc[way + "_bytes"], 1), "missing RPC bytes")
    folds = x.get("folds", 0)
    admissions = x["admissions"]
    trims = admissions * folds - (3 if name == "late" else 1 if name == "loss" else 0)
    check(
        rpc["calls"] == r["launched"] + 1 + 2 * admissions - int(name == "loss") + folds + trims,
        "extra exchange call",
    )
    peer = x.get("peer_bytes", 0) + x.get("peer_requests", 0)
    check(
        peer == x["peer_reserved"] and peer + x["owner_wire"] <= x["charged"] <= 512 * MIB,
        "peer byte budget",
    )
    storage = tx["data"]["rx"] + tx["index"]["rx"]
    control = rpc["request_bytes"] + rpc["response_bytes"]
    meters = r["meters"]
    net = interfaces(
        [{k: m[k] for k in ("rx", "tx")} for m in meters],
        dict(storage=storage, total=storage + control + peer),
    )
    for m in meters[:-1]:
        integer(m["peak_kib"], 1, 256 * 1024)
        integer(m["cpu_us"])
        check(("written" in m) == ("read" in m) == (suite == "retry"), "disk meter scope")
        if suite == "retry":
            check(
                integer(m["written"]) % 512 == integer(m["read"]) % 512 == 0, "disk block counters"
            )
    return dict(
        tx=net["interfaceTx"],
        rx=net["interfaceRx"],
        payload=storage + control + peer,
        control=control,
        peer=peer,
        storage=storage,
        gets=tx["data"]["get"] + tx["index"]["get"],
        write=sum(m.get("written", 0) for m in meters[:-1]),
        retained=x.get("disk_retained_written", 0),
        peak=max(m["peak_kib"] for m in meters[:-1]),
        hostWait=r["observed"]["host_wait_ns"] / 1e6,
        pipe=r["observed"]["pipe_bytes"],
    )


def audit_row(suite, r, seen):
    name = r["name"]
    t = control(suite, name)
    s, x = r["settings"], r["exchange"]
    loss = name == "loss"
    n = FILES[suite]
    selected = 23 if n == 45 else n
    check(
        r["answer"] == reference(suite)[1]
        and r["engine"] in ENGINES
        and r["worker"] == FINGERPRINTS[r["engine"]]
        and r["gather"]["rc"] == 0
        and not r["scan"]
        and r["handoff"] == "direct"
        and r["inventory"] == n
        and r["files"] == selected,
        "answer, handoff, version or coverage",
    )
    check(
        s["pool"]
        == dict(attempts=3, batch_files=t.batch, exchange_mib=512, partial_mib=8, readers=4)
        and s["window"] == t.window
        and s["timeout"] == TIMEOUT
        and s["codec"] == "zlib1"
        and s["compact"]
        and s["reuse"]
        and not s["merge_all"]
        and not s["replay"]
        and s["query"] == digest(t.query.sql.encode())
        and r["input_pins"] == s["pins"],
        "unmatched query budget",
    )
    check(
        s["options"]
        == dict(
            OPTIONS,
            cache_pages=8,
            data_cache_mib=0,
            engine="zero",
            frame=8,
            groups=8192,
            index_window=4,
            prefetch_files=False,
            result_mib=64,
            scan=False,
            scratch_mib=48,
            stage_mib=4096,
            workers=6,
        ),
        "changed resource limits",
    )
    check(
        r["charged_gets"] <= OPTIONS["reads"]
        and r["charged_bytes"] <= OPTIONS["data_mib"] * MIB
        and r["index_bytes"] <= OPTIONS["index_mib"] * MIB
        and r["index_gets"] <= OPTIONS["index_gets"]
        and r["partial_bytes"] <= s["pool"]["exchange_mib"] * MIB
        and x["peak_map_wire"] <= 32 * MIB
        and r["data_gets"] == r["rpc"]["accepted_reads"] - x.get("recreated_gets", 0)
        and x["peak_window"] <= t.window
        and r["ns"] > 0,
        "job ceiling",
    )
    check(
        len(r["inputs"]) == 1
        and len(s["pins"]) == 1
        and r["binding"] == dict(left=t.key, op=t.op, limit=0, right=0),
        "unexpected relational binding",
    )
    child = r["inputs"][0]
    hexword(child["partial_sha"])
    hexword(s["pins"][0])
    hexword(r["storage"]["ranges"])
    check(digest(encode([hexword(child["plan_sha"])])) == r["plan_sha"], "changed plan")
    for k in (
        "index_bytes",
        "index_gets",
        "data_bytes",
        "data_gets",
        "charged_bytes",
        "charged_gets",
        "launched",
        "tasks",
        "files",
        "retries",
        "partial_bytes",
        "selection_ns",
        "worker_cpu_us",
    ):
        check(integer(r[k]) == child[k], "changed stage counters")
    check(
        x["fan"] == 1
        and r["tasks"] == r["stats"]["consumed"]
        and r["launched"] == r["tasks"] + r["retries"]
        and r["retries"] == (64 if loss else 0),
        "partial count or accidental replay",
    )
    if name != "auto":
        check("packing" not in child and r["tasks"] == ceil(selected / t.batch), "fixed batching")
    else:
        a = child["packing"]
        check(
            a["gets"] == a["mib"] == 8
            and 0 < a["max_files"] <= 8
            and ceil(selected / 8) <= r["tasks"] <= selected,
            "automatic batch ceiling",
        )
        if not a["singles_over_target"]:
            check(0 < a["max_bytes"] <= 8 * MIB and 0 < a["max_gets"] <= 8, "packed past target")
    owners(t, r, seen, disk_cap=x.get("run_limit"))
    schedule(suite, name, r)
    net = transfers(suite, name, r)
    ms = r["ns"] / 1e6
    total = r["deployment"]["worker_ns"] / 1e9
    standby = total - x["slot_ns"] / 1e9
    check(standby >= -0.001, "more occupied slots than billed")
    return dict(
        **net,
        ms=ms,
        tasks=r["tasks"],
        work=total,
        allocated=x["slot_ns"] / 1e9,
        idle=max(0, standby),
        busy=x["map_busy_ns"] / 1e9,
        queue=x["max_wait_ns"] / 1e6,
        wait=r["rpc"]["span_ns"] / 1e6,
        selection=r["selection_ns"] / 1e6,
        pace=x.get("rate_wait_ns", 0) / 1e6,
        drain=x.get("max_drain_ns", 0) / 1e6,
        boot=max(r["deployment"].get("boot_ns", [0])) / 1e6,
        cleanup=max(r["deployment"].get("stopped_ns", [0])) / 1e6
        - r["deployment"].get("stop_ns", 0) / 1e6,
        before=r["wait_s"],
        cpu=sum(m["cpu_us"] for m in r["meters"][:-1]) / 1e6,
        deadline=ms > DEADLINES[suite],
    )


def audit(suite, a):
    ref, ans = reference(suite)
    check(
        a["suite"] == suite
        and a["reps"] == SCHEDULE[suite][0]
        and a["version"] == "2.0.1"
        and a["oracle"] == ans
        and all(a["source"][k] == v for k, v in ref.items()),
        "unverified source",
    )
    node = a["nodes"]
    cap = dict(
        cpu=1,
        ram=256 * MIB,
        tmp=340 * MIB,
        oom=0,
        swap=0,
        control=digest((ROOT / "benchmarks/scatter/duck_control.py").read_bytes()),
    )
    check(
        node["cap"] == cap
        and node["target"] == "mirror"
        and node["mib_s"] == 64
        and node["delay_ms"] == 0
        and node["spill_mib"] == (192 if suite == "retry" else 0)
        and node["peer_control"]
        == digest((ROOT / "benchmarks/platforms/peer_control.py").read_bytes()),
        "unmatched CPU, RAM, control or link",
    )
    fixture = node["mirror"]
    check(
        fixture["storage"] == "volume"
        and fixture["read_only"]
        and fixture["host_binds"] == fixture["compute_mounts"] == 0,
        "mirror isolation",
    )
    check(min(node["host_start"]["free_gib"], node["host_end"]["free_gib"]) >= 24, "disk reserve")
    seen = set()
    same = {}
    results = {}
    for r, (rep, name, e) in zip(a["rows"], order(suite), strict=True):
        check(
            r["suite"] == suite
            and len(node["images"]) == 2
            and [hexword(v, 16) for v in r["images"]] == node["images"],
            "changed deployment images",
        )
        check((r["rep"], r["name"], r["engine"]) == (rep, name, e), "changed pairing or order")
        check(r["host"]["free_gib"] >= 24 and r["wait_s"] >= 1, "missing host preflight")
        paced = "mac" in r["host"]
        check(same.setdefault("paced", paced) == paced, "different preflight rules")
        if paced:
            check(permits(r["host"]["mac"]) and r["wait_s"] >= 2, "insufficient Mac headroom")
        for key in (
            "input_pins",
            "plan_sha",
            "binding",
            "data_bytes",
            "index_bytes",
            "index_gets",
            "data_gets",
        ):
            check(same.setdefault(key, r[key]) == r[key], "different planned reads")
        bucket = "lost" if name == "loss" else "normal"
        check(same.setdefault(bucket, r["storage"]) == r["storage"], "different range fingerprints")
        item = audit_row(suite, r, seen)
        results.setdefault((name, e), []).append(item)
    rows = []
    for name in SCHEDULE[suite][1]:
        row = dict(name=name, label=LABELS[name])
        for engine in ENGINES:
            samples = results[(name, engine)]
            per = {
                key: round(median(s[key] for s in samples), 4)
                for key in samples[0]
                if key != "deadline"
            }
            per.update(
                misses=sum(s["deadline"] for s in samples),
                qps=round(len(samples) * 1000 / sum(s["ms"] for s in samples), 4),
                ram=max(s["peak"] for s in samples),
                maxWait=round(max(s["queue"] for s in samples), 4),
            )
            if len(samples) >= 20:
                per.update(
                    p95=round(sorted(s["ms"] for s in samples)[ceil(len(samples) * 0.95) - 1], 4)
                )
            row[engine] = per
        rows.append(row)
    readings = [r["host"]["mac"] for r in a["rows"] if "mac" in r["host"]]
    return dict(
        reps=a["reps"],
        host=dict(
            samples=len(readings),
            warnings=sum(r["pressure"] == 2 for r in readings),
            max_swap_bytes=max((r["swap_bytes"] for r in readings), default=None),
            min_free_gib=min(r["host"]["free_gib"] for r in a["rows"]),
        ),
        correct=len(a["rows"]),
        puts=0,
        deadline=DEADLINES[suite],
        groups=rows,
        source=ref["files"],
        ranges=same["normal"]["ranges"],
        host_wait_s=sum(r["wait_s"] for r in a["rows"]),
    )


def read(suite, folder=RESULT, prefix="capacity"):
    path = folder / f"{prefix}-{suite}.json.gz"
    if not path.is_file() and folder != RESULT:
        path = folder / f"{prefix}-{suite}.gz"
    with gzip.open(path) as source:
        return json.load(source)


def summaries(folder=RESULT, prefix="capacity", suites=tuple(SCHEDULE)):
    first = None
    results = {}
    for s in suites:
        raw = read(s, folder, prefix)
        current = raw["nodes"]["images"]
        if first is None:
            first = current
        check(current == first, "different study images")
        results[s] = audit(s, raw)
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--folder", type=Path, default=RESULT)
    p.add_argument("--prefix", default="capacity")
    p.add_argument("--suites", nargs="+", choices=tuple(SCHEDULE), default=list(SCHEDULE))
    p.add_argument("--dump", action="store_true")
    args = p.parse_args()
    data = summaries(args.folder, args.prefix, args.suites)
    if args.dump:
        print(json.dumps(data, indent=2))
    if args.folder == RESULT:
        report = json.loads(DASHBOARD.read_text())["capacity"]
        for k, row in data.items():
            check(
                all(report["studies"][k][f] == v for f, v in row.items()),
                "stale measured dashboard",
            )
    print(
        "Verified",
        sum(s["correct"] for s in data.values()),
        "paired-trial answers, range fingerprints, resource caps and zero object writes",
    )


if __name__ == "__main__":
    main()
