"""Read-only offline audit. Validate trial receipts before deriving any chart."""

import argparse
import gzip
import json
import math
import sys
from collections import Counter
from dataclasses import asdict
from itertools import pairwise, product
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / k) for k in ("elastic", "scatter", "remote_stream", "movielens")]
from design import ENGINES, HOLDS, MIXES, ORDERS, design, fit, limits, mixed_design
from exchange_wire import DUCK_SHA
from native import Partial
from r2_pages import MIB, check, digest, encode, hexword, integer
from remote_worker import MAX_REQUEST, MAX_RESPONSE

RESULT = HERE.parent / "results/platforms"
PACK = RESULT / "measurements.json.gz"
DASHBOARD = HERE.parent / "results/movielens/status.json"
LAB = ROOT / ".build/platforms/lab"
KINDS = ("mac", "native", "pods")
WIDTHS = (1, 4, 16)
PAGES = (2048, 512, 128)
SOURCES = (
    "pin1",
    "pin2",
    "repeated",
    "million",
    "holdout",
    "directory",
    "directory-512",
    "directory-128",
)
FINGERPRINTS = {"zero": Partial.binary_sha, "duckdb": DUCK_SHA}


def extract(folder, nodes):
    def lines(name):
        return [json.loads(line) for line in (folder / (name + ".jsonl")).read_bytes().splitlines()]

    def read(name):
        return json.loads((folder / (name + ".json")).read_bytes())

    refs = {}
    for dataset in SOURCES:
        d = read(dataset + "/reference")
        refs[dataset] = {
            "files": d["files"],
            "rows": d["rows"],
            "duckdb": d["duckdb"],
            "cases": {
                k: {a: v for a, v in c["answer"].items() if a != "preview"}
                for k, c in d["cases"].items()
            },
        }
    refs["holdout"]["bytes"] = read("holdout/reference")["bytes"]
    layouts = {}
    for width in PAGES:
        tag = "" if width == 2048 else "-" + str(width)
        layouts[str(width)] = {
            "index": read("directory" + tag + "/model"),
            "trials": lines("scale" + tag),
        }
    return {
        "version": 1,
        "references": refs,
        "portable": read("portable"),
        "faults": read("disruption"),
        "bursts": lines("bursts"),
        "profiles": read("profiles"),
        "mac": lines("heldout"),
        "native": lines("native-eval"),
        "pods": lines("pod-eval"),
        "overlap": lines("mixed"),
        "layouts": layouts,
        "node_loss": {
            e: json.loads((nodes / ("node-loss-" + e + ".json")).read_bytes()) for e in ENGINES
        },
    }


def saved():
    with gzip.open(PACK, "rb") as f:
        buf = f.read(8 * MIB + 1)
    check(len(buf) <= 8 * MIB, "evidence expanded past limit")
    return json.loads(buf)


def validate_row(r, refs, *, runtimes=("pod", "lambda")):
    d = refs[r["dataset"]]
    check(
        d["duckdb"] == "2.0.1" and r["result"] == d["cases"][r["query"]], "wrong reference answer"
    )
    check(
        r["runtime"] in runtimes and r["worker"] == FINGERPRINTS[r["engine"]],
        "wrong runtime",
    )
    for name in ("spec_id", "plan_sha", "partial_sha"):
        hexword(r[name])
    for name in (
        "ns",
        "waves_ns",
        "feed_ns",
        "finish_ns",
        "index_bytes",
        "index_gets",
        "data_gets",
        "data_bytes",
        "charged_bytes",
        "retries",
        "restored",
        "launched",
        "files",
        "groups",
        "tasks",
        "partial_bytes",
    ):
        integer(r[name])
    t = r["tasks"]
    check(
        r["files"] <= d["files"] and t == (r["files"] + r["batch"] - 1) // r["batch"],
        "assignment count",
    )
    check(
        t <= r["files"] <= r["groups"] and r["peak_tasks"] <= min(16, 2 * r["readers"]),
        "wave bound",
    )
    check(0 < r["index_gets"] and 0 < r["index_bytes"], "missing index")
    check(r["ns"] >= r["waves_ns"] + r["feed_ns"] + r["finish_ns"] > 0, "query timer")
    rpc = r["rpc"]
    storage = r["storage"]
    check(integer(storage["puts"]) == 0, "remote write")
    check(
        rpc.get("calls", 0) == r["launched"] and rpc.get("peak_calls", 0) <= r["readers"],
        "invocation count",
    )
    if r["launched"]:
        check(
            0 < integer(rpc["span_ns"]) <= integer(rpc["worker_ns"]) <= integer(rpc["call_ns"])
            and 0 < integer(rpc["instances"]) <= min(64, r["launched"])
            and 0 < integer(rpc["peak_calls"]) <= r["launched"],
            "invalid worker metering",
        )
        for field, peak in (("request_bytes", "max_request"), ("response_bytes", "max_response")):
            check(
                0 < integer(rpc[peak]) <= integer(rpc[field]) <= rpc[peak] * r["launched"],
                "invalid message totals",
            )
    else:
        check(rpc == {"instances": 0}, "unexpected worker transfer")
    check(
        0 <= rpc.get("max_request", 0) <= MAX_REQUEST
        and 0 <= rpc.get("max_response", 0) <= MAX_RESPONSE,
        "wire budget",
    )
    check(
        rpc.get("accepted_reads", 0) == storage["known_gets"] <= r["charged_gets"]
        and storage["known_bytes"] <= r["charged_bytes"],
        "unaccounted reads",
    )
    if r["handoff"] == "direct":
        check(r["restored"] == 0 and r["epoch"] == 0, "unexpected journal")
        check(
            r["launched"] == t + r["retries"] and rpc.get("lost", 0) == r["retries"],
            "missing retry",
        )
        check(
            storage["known_bytes"] >= r["data_bytes"] and storage["known_gets"] >= r["data_gets"],
            "too little confirmed data",
        )
        if not r["retries"]:
            check(
                storage["known_bytes"] == r["data_bytes"] == r["charged_bytes"]
                and storage["known_gets"] == r["data_gets"] == r["charged_gets"],
                "extra reads",
            )
    else:
        check(
            r["handoff"] == "disk" and r["epoch"] >= 2 and r["launched"] + r["restored"] == t,
            "resume",
        )
    if not t:
        check(
            not any(
                [r["launched"], r["groups"], r["data_bytes"], r["data_gets"], rpc["instances"]]
            ),
            "miss launched work",
        )


def check_fixed(rows):
    check(all(r["handoff"] == "direct" and not r["retries"] for r in rows), "non-steady comparison")
    for key in (
        "plan_sha",
        "data_gets",
        "data_bytes",
        "index_gets",
        "index_bytes",
        "files",
        "groups",
        "tasks",
    ):
        check(len({r[key] for r in rows}) == 1, "different indexed work")
    zeros = [r["partial_sha"] for r in rows if r["engine"] == "zero"]
    check(len(set(zeros)) <= 1, "different ZeroDuck partial bytes")


def validate_mix(block, cell):
    check(block["cell"] == cell, "overlap design changed")
    _, runtime, engine, name, policies = cell
    for mode, trial in zip(policies, block["outcomes"], strict=True):
        cap = limits(mode)
        rows = trial["rows"]
        summary = trial["summary"]
        check(
            all(summary[k] == 0 for k in ("queued", "waiting", "running", "inflight", "admitted")),
            "unfinished work",
        )
        check(
            1 <= summary["peak_queries"] <= cap["active"]
            and 1 <= summary["peak_slots"] <= 4
            and 1 <= summary["peak_bytes"] <= cap["max_inflight_bytes"],
            "shared concurrency",
        )
        check(
            summary["bytes"]
            == sum(r["index_bytes"] + r["data_bytes"] for r in rows)
            <= cap["max_bytes"]
            and summary["gets"]
            == sum(r["index_gets"] + r["data_gets"] for r in rows)
            <= cap["max_gets"]
            and summary["calls"] == sum(r["launched"] for r in rows) <= cap["max_calls"],
            "shared read accounting",
        )
        for r, (data, key, deadline) in zip(rows, MIXES[name], strict=True):
            check(
                (r["dataset"], r["query"], r["engine"], r["runtime"], r["readers"])
                == (data, key, engine, runtime, 4),
                "wrong overlapping query",
            )
            check(
                r["reserved"]
                == {"data": r["data_bytes"], "index": r["index_bytes"], "calls": r["launched"]},
                "unreserved transfer",
            )
            s = r["sizing"]
            check(
                s["deadline_ms"] == deadline
                and s["fixed"] == (None if mode == "auto" else 4)
                and s["queue_ms"] == math.ceil(r["admission_ns"] / 1e6)
                and s["met"] == (r["ns"] + s["queue_ms"] * 1000000 <= deadline * 1000000)
                and r["rpc"].get("peak_calls", 0) <= s["peak_readers"] <= 4
                and s["attempts"] == r["launched"] <= 32
                and s["charged_worker_ms"] <= 60000,
                "shared deadline or quota",
            )
            check(
                0
                < r["ns"] + integer(r["admission_ns"])
                <= r["elapsed_ns"]
                <= trial["elapsed_ns"] - integer(r["arrival_ns"])
                and 0 <= integer(r["slot_wait_ns"]) <= 4 * r["ns"],
                "shared query timer",
            )
    for group in zip(*(a["rows"] for a in block["outcomes"]), strict=True):
        check_fixed(group)
        check(len({r["spec_id"] for r in group}) == 1, "changed requests during overlap")


def verify(snapshot):
    check(snapshot["version"] == 1, "receipt version")
    raw = encode(snapshot)
    for token in (
        b"://",
        b"X-Amz-",
        b"EMULATOR",
        b"/Users/",
        b"token_file",
        b"key_file",
        b"credentials",
        b"Bearer ",
    ):
        check(token not in raw, "private deployment content")
    refs = snapshot["references"]
    check(
        set(refs) == set(SOURCES)
        and refs["holdout"]["files"] == 97
        and refs["holdout"]["rows"] == 1683133
        and refs["holdout"]["bytes"] == 11658813,
        "inventory identity",
    )
    check(
        refs["pin1"]["cases"]["winner"]["sha"] == digest(b"42,48\n")
        and refs["pin2"]["cases"]["winner"]["sha"] == digest(b"11,200\n"),
        "snapshot identity",
    )
    by_case = {}

    def record(row):
        validate_row(row, refs)
        pair = (row["dataset"], row["query"])
        values = (
            row["plan_sha"],
            row["files"],
            row["data_bytes"],
            row["data_gets"],
            row["index_bytes"],
        )
        check(by_case.setdefault(pair, values) == values, "different coverage across runs")

    cases = Counter()
    portable = snapshot["portable"]
    for row in portable:
        record(row)
        cases[(row["dataset"], row["query"], row["engine"], row["runtime"])] += 1
    expected = list(product(("pin1",), refs["pin1"]["cases"])) + [
        ("pin2", "winner"),
        ("repeated", "missing"),
        ("repeated", "one"),
        ("repeated", "long"),
        ("million", "distinct"),
    ]
    wanted = Counter()
    for name, key in expected:
        rows = [r for r in portable if r["dataset"] == name and r["query"] == key]
        check_fixed(rows)
        for engine in ENGINES:
            if engine == "duckdb" and key in ("count-only", "sum-only"):
                continue
            for dst in ("lambda", "pod"):
                wanted[name, key, engine, dst] += 1
            matching = [r for r in rows if r["engine"] == engine]
            check(len({r["spec_id"] for r in matching}) == 1, "runtimes received different tasks")
    check(cases == wanted and len(portable) == 64, "missing runtime comparison")
    faults = snapshot["faults"]
    check(all(len(faults[k]) == 2 for k in ("loss", "crash", "scale", "stale")), "fault inventory")
    for i, kind in enumerate(("lambda", "pod")):
        lost = faults["loss"][i]
        for k in ("clean", "replay"):
            record(lost[k])
        check(
            lost["clean"]["runtime"] == kind
            and lost["replay"]["runtime"] == kind
            and lost["replay"]["retries"] == 1
            and lost["replay"]["spec_id"] == lost["clean"]["spec_id"]
            and lost["replay"]["partial_sha"] == lost["clean"]["partial_sha"],
            "lost reply",
        )
        check(
            faults["stale"][i]
            == {"runtime": kind, "fault": "stale receipt", "output_bytes": 0, "calls": 1},
            "stale answer escaped",
        )
        crash = faults["crash"][i]
        a, b = crash["resumed"], crash["closed"]
        record(a)
        record(b)
        check(
            crash["origin"] == kind == b["runtime"]
            and a["runtime"] != kind
            and a["spec_id"] == b["spec_id"]
            and a["partial_sha"] == b["partial_sha"]
            and a["epoch"] == 2
            and b["epoch"] == a["epoch"]
            and (a["restored"], a["launched"]) == (4, 2)
            and b["restored"] == 6
            and b["storage"]["known_bytes"] == 0,
            "wrong recovery",
        )
        scale = faults["scale"][i]
        r = scale["query"]
        n = scale["subsequent"]
        record(r)
        record(n)
        marks = scale["events_ns"]
        ticks = [
            marks[k]
            for k in (
                "held",
                "pin_changed",
                "four_ready",
                "delete",
                "retry",
                "first_wave",
                "one_ready",
                "done",
            )
        ]
        check(
            all(a < b for a, b in pairwise(ticks))
            and r["engine"] == ENGINES[i] == n["engine"]
            and r["retries"] > 0
            and r["runtime"] == n["runtime"] == "pod"
            and r["dataset"] == "pin1"
            and n["dataset"] == "pin2"
            and r["query"] == n["query"] == "winner",
            "scale race",
        )
    observed = Counter()
    check(set(snapshot["node_loss"]) == set(ENGINES), "incomplete node trial")
    for engine, x in snapshot["node_loss"].items():
        before, after = x["clean"], x["recovered"]
        for lost, r in enumerate((before, after)):
            record(r)
            res = r["reservations"]
            check(
                (r["engine"], r["dataset"], r["query"], r["runtime"], r["tasks"])
                == (engine, "pin1", "winner", "pod", 12)
                and r["retries"] == lost
                and r["rpc"]["instances"] == 2 - lost
                and r["rpc"].get("lost", 0) == lost,
                "wrong cross-node execution",
            )
            check(
                res["held_slots"] == lost
                and res["peak_slots"] == 2
                and not res["running"]
                and not res["admitted"]
                and res["calls"] == 12 + lost
                and res["gets"] == r["index_gets"] + r["charged_gets"]
                and res["bytes"] == r["index_bytes"] + r["charged_bytes"]
                and res["inflight"] == res["held_bytes"] == r["charged_bytes"] - r["data_bytes"]
                and (res["held_bytes"] > 0) == bool(lost),
                "lost reservation",
            )
        check(
            before["spec_id"] == after["spec_id"]
            and (engine != "zero" or before["partial_sha"] == after["partial_sha"])
            and integer(x["setup_ns"]) > 0
            and integer(x["recovery_ns"]) > 0,
            "node retry identity",
        )
    for b in snapshot["bursts"]:
        rep, width, engine, warm = b["block"]
        observed[rep, width, engine] += 1
        rows = b["rows"]
        check(warm == 7 and len(rows) == 8 and b["launch_ns"] > 0, "burst schedule")
        check_fixed(rows)
        for r in rows:
            record(r)
            check(
                (r["dataset"], r["query"], r["engine"], r["runtime"])
                == ("repeated", "long", engine, "lambda")
                and r["readers"] == width == r["rpc"]["instances"]
                and r["tasks"] == 16,
                "wrong burst",
            )
    check(observed == Counter(product(range(3), WIDTHS, ENGINES)), "missing burst block")
    for e in ENGINES:
        check(
            snapshot["profiles"][e] == asdict(fit(snapshot["bursts"], e)),
            "profile changed after calibration",
        )
    for kind in KINDS:
        n = 4 if kind == "pods" else 16
        for b, cell in zip(snapshot[kind], design(), strict=True):
            cell[-1][:] = [v for v in cell[-1] if not v or v <= n]
            check(b["block"] == cell, "policy schedule drift")
            _, query, target, engine, order = cell
            rows = b["rows"]
            check_fixed(rows)
            check(len({r["spec_id"] for r in rows}) == 1, "different tasks within a block")
            for cap, r in zip(order, rows, strict=True):
                record(r)
                check(
                    r["dataset"] == "holdout"
                    and r["runtime"] == ("pod" if n == 4 else "lambda")
                    and r["query"] == query
                    and r["engine"] == engine
                    and r["readers"] == n,
                    "wrong held-out row",
                )
                s = r["sizing"]
                check(
                    s["policy"] == ("fixed" if cap else "auto")
                    and s["fixed"] == cap
                    and s["deadline_ms"] == target
                    and s["queue_ms"] == 0
                    and s["met"] == (r["ns"] <= target * 1_000_000),
                    "deadline classification",
                )
                check(
                    integer(s["charged_worker_ms"]) * 1_000_000 >= r["rpc"].get("call_ns", 0)
                    and integer(s["active_slot_ns"]) >= r["waves_ns"]
                    and integer(s["active_slot_ns"]) <= r["waves_ns"] * max(1, s["peak_readers"]),
                    "incorrect cost accounting",
                )
                check(
                    r["rpc"].get("peak_calls", 0) <= s["peak_readers"] <= min(cap or n, r["tasks"])
                    and s["peak_inflight_bound"] <= 32 * MIB
                    and r["launched"] == s["attempts"] <= 32
                    and s["charged_worker_ms"] <= s["worker_budget_ms"] == 60000,
                    "sizing quota",
                )
                check(
                    sum(s["waves"].values()) == math.ceil(r["tasks"] / min(n * 2, 16))
                    and max(map(int, s["waves"]), default=0) == s["peak_readers"],
                    "wrong wave count",
                )
                check(
                    bool(s["first"]) == bool(r["tasks"])
                    and (not cap or s["peak_readers"] == min(cap, r["tasks"])),
                    "wrong concurrency",
                )
    check(len(snapshot["overlap"]) == len(list(mixed_design())), "incomplete shared experiment")
    for block, cell in zip(snapshot["overlap"], mixed_design(), strict=True):
        validate_mix(block, cell)
        for outcome in block["outcomes"]:
            for row in outcome["rows"]:
                record(row)
    coverage = {}
    check(set(snapshot["layouts"]) == set(map(str, PAGES)), "missing layout")
    for width in PAGES:
        current = snapshot["layouts"][str(width)]
        m = current["index"]
        name = "directory" + ("" if width == 2048 else "-" + str(width))
        check(
            m["page_files"] == width
            and m["files"] == refs[name]["files"] == 1_953_125
            and m["physical_files"] == 39
            and m["physical_bytes"] == 74744
            and m["fanout"] == 128
            and m["mode"] == "emulator"
            and refs[name] == refs["directory"],
            "different repetition model",
        )
        expected = set()
        for key, selected in (
            ("missing", 0),
            ("one", 1),
            ("last", 1),
            ("local2048", 2048),
            ("scatter2048", 2048),
        ):
            caps = [None] if selected < 2 else ([1, 4, None] if width == 2048 else [4])
            expected.update((key, c, e) for c in caps for e in ENGINES)
        for trial in current["trials"]:
            key, cap, e = trial["cell"]
            check((key, cap, e) in expected, "changed directory comparison")
            expected.remove((key, cap, e))
            r = trial["row"]
            record(r)
            check(
                (r["dataset"], r["query"], r["engine"], r["sizing"]["fixed"]) == (name, key, e, cap)
                and not r["retries"]
                and r["runtime"] == "lambda"
                and r["readers"] == 16,
                "directory mode",
            )
            check(
                r["files"]
                == m["posts"].get(
                    {
                        "missing": "0",
                        "one": "-2147483648",
                        "last": "2147483647",
                        "local2048": "2",
                        "scatter2048": "-3",
                    }[key],
                    0,
                ),
                "logical file count",
            )
            sig = (r["plan_sha"], r["data_bytes"], r["data_gets"], r["files"], r["result"]["sha"])
            check(coverage.setdefault(key, sig) == sig, "changed plan across page sizes")
        check(not expected, "incomplete page comparison")
    return True


def quant(values, p=0.5):
    ordered = sorted(values)
    return median(ordered) if p == 0.5 else ordered[math.ceil(p * len(ordered)) - 1]


def ms(ns):
    return round(ns / 1e6, 2)


def traffic(r):
    return (
        r["storage"]["known_bytes"]
        + r["index_bytes"]
        + r["rpc"].get("request_bytes", 0)
        + r["rpc"].get("response_bytes", 0)
    )


def aggregate(rows):
    n = len(rows)
    durations = [r["ns"] for r in rows]
    return {
        "n": n,
        "median": ms(median(durations)),
        "p95": ms(quant(durations, 0.95)) if n >= 20 else None,
        "workerMs": ms(sum(r["rpc"].get("worker_ns", 0) for r in rows) / n),
        "network": round(sum(traffic(r) for r in rows) / n),
        "missed": sum(not r["sizing"]["met"] for r in rows if "sizing" in r),
    }


def shared_table(blocks):
    out = {}
    for rt, engine, name in product(("lambda", "pod"), ENGINES, MIXES):
        current = [b for b in blocks if b["cell"][1:4] == [rt, engine, name]]
        order = out[rt + "-" + engine + "-" + name] = {}
        for policy in ORDERS:
            trials = [b["outcomes"][b["cell"][-1].index(policy)] for b in current]
            med = median(t["elapsed_ns"] for t in trials)
            sample = min(trials, key=lambda t: abs(t["elapsed_ns"] - med))
            rows = [r for t in trials for r in t["rows"]]
            record = order[policy] = {
                "makespan": ms(med),
                "trials": len(trials),
                "payload": round(sum(traffic(r) for r in rows) / len(trials)),
                "bytes": trials[0]["summary"]["bytes"],
                "gets": trials[0]["summary"]["gets"],
                "slots": max(t["summary"]["peak_slots"] for t in trials),
                "queries": max(t["summary"]["peak_queries"] for t in trials),
                "sample": [
                    [ms(r["arrival_ns"]), ms(r["admission_ns"]), ms(r["elapsed_ns"])]
                    for r in sample["rows"]
                ],
            }
            for name2, target in (("short", 100), ("bulk", 750)):
                values = [r["elapsed_ns"] for r in rows if r["sizing"]["deadline_ms"] == target]
                record[name2] = {
                    "n": len(values),
                    "median": ms(median(values)),
                    "p95": ms(quant(values, 0.95)) if len(values) >= 20 else None,
                    "missed": sum(v > target * 1000000 for v in values),
                }
    return out


def summary(s):
    verify(s)
    policy = {}
    for kind in KINDS:
        groups = {}
        for b in s[kind]:
            for row in b["rows"]:
                key = row["engine"], str(row["sizing"]["fixed"] or "auto")
                groups.setdefault(key, []).append(row)
        policy[kind] = {}
        for (engine, cap), rows in groups.items():
            table = policy[kind].setdefault(engine, {})
            item = aggregate(rows)
            item["targets"] = {
                str(t): aggregate([r for r in rows if r["sizing"]["deadline_ms"] == t])
                for t in (350, 1000)
            }
            item["peaks"] = {
                str(k): v
                for k, v in sorted(Counter(r["sizing"]["peak_readers"] for r in rows).items())
            }
            item["details"] = {}
            for name in HOLDS:
                part = [r for r in rows if r["query"] == name]
                base = part[0]
                item["details"][name] = dict(
                    aggregate(part),
                    files=base["files"],
                    tasks=base["tasks"],
                    index=base["index_bytes"],
                    parquet=base["data_bytes"],
                    gets=base["index_gets"] + base["data_gets"],
                    maxCalls=max(r["rpc"].get("peak_calls", 0) for r in part),
                    maxInstances=max(r["rpc"]["instances"] for r in part),
                )
            table[cap] = item
    burst = {}
    for engine in ENGINES:
        burst[engine] = {}
        for width in WIDTHS:
            blocks = [b for b in s["bursts"] if b["block"][1:3] == [width, engine]]
            warm = [r for b in blocks for r in b["rows"][1:]]
            cold = [b["rows"][0] for b in blocks]
            burst[engine][str(width)] = {
                "warm": aggregate(warm),
                "cold": aggregate(cold),
                "provision": ms(median(b["launch_ns"] for b in blocks)),
                "gets": warm[0]["index_gets"] + warm[0]["data_gets"],
            }

    def phases(r):
        return {
            "total": ms(r["ns"]),
            "workers": ms(r["waves_ns"]),
            "merge": ms(r["finish_ns"] + r["feed_ns"]),
            "calls": r["launched"],
            "ranges": r["data_gets"],
            "index": r["index_bytes"],
            "data": r["data_bytes"],
            "grants": r["rpc"]["request_bytes"],
            "replies": r["rpc"]["response_bytes"],
            "network": traffic(r),
            "groups": r["result"]["rows"],
            "scratch": r["final_scratch"],
        }

    spill = {
        r["runtime"] + "-" + r["engine"]: phases(r)
        for r in s["portable"]
        if r["dataset"] == "million"
    }
    scale = {}
    for test in s["faults"]["scale"]:
        ev = test["events_ns"]
        r = test["query"]
        scale[r["engine"]] = {
            "retries": r["retries"],
            "grow": ms(test["scale_up_ns"]),
            "down": ms(ev["one_ready"] - ev["first_wave"]),
            "recovery": ms(ev["first_wave"] - ev["delete"]),
            "confirmed": r["storage"]["known_bytes"],
            "reserved": r["charged_bytes"],
        }
    root = s["references"]["holdout"]
    count = sum(len(row["rows"]) for k in KINDS for row in s[k])
    pages = {}
    for width, d in s["layouts"].items():
        runs = {}
        for trial in d["trials"]:
            key, cap, e = trial["cell"]
            row = trial["row"]
            name = key + "-" + e + "-" + str(cap or "auto")
            runs[name] = {
                "ms": ms(row["ns"]),
                "selection": ms(row["selection_ns"]),
                "network": traffic(row),
                "index": row["index_bytes"],
                "parquet": row["data_bytes"],
                "gets": row["index_gets"],
                "ranges": row["data_gets"],
                "peak": row["peak_tasks"],
                "readers": row["sizing"]["peak_readers"],
            }
        pages[width] = {
            "build": round(d["index"]["build_s"], 2),
            "check": round(d["index"]["verify_s"], 2),
            "auditBytes": d["index"]["audit_index_bytes"],
            "runs": runs,
        }
    mixed = sum(len(t["rows"]) for b in s["overlap"] for t in b["outcomes"])
    return {
        "shared": shared_table(s["overlap"]),
        "overlap": mixed,
        "scale": scale,
        "nodeLoss": {
            e: {
                "ms": ms(x["recovery_ns"]),
                "lost": x["recovered"]["reservations"]["held_bytes"],
                "index": x["clean"]["index_bytes"],
                "required": x["clean"]["data_bytes"],
                "charged": x["recovered"]["charged_bytes"],
                "requests": x["recovered"]["reservations"]["gets"],
                "original": x["clean"]["reservations"]["gets"],
            }
            for e, x in s["node_loss"].items()
        },
        "portable": len(s["portable"]),
        "sizing": count,
        "pages": pages,
        "matched": count
        + mixed
        + len(s["portable"])
        + sum(len(b["rows"]) for b in s["bursts"])
        + sum(len(p["runs"]) for p in pages.values()),
        "inventory": {k: root[k] for k in ("rows", "files", "bytes", "duckdb")},
        "policy": policy,
        "burst": burst,
        "spill": spill,
        "crash": [
            {
                "origin": item["origin"],
                "reused": item["resumed"]["restored"],
                "launched": item["resumed"]["launched"],
                "reread": item["resumed"]["storage"]["known_bytes"],
                "reopened": item["closed"]["storage"]["known_bytes"],
            }
            for item in s["faults"]["crash"]
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture", type=Path, metavar="NEW_FOLDER")
    p.add_argument(
        "--single-node", type=Path, default=LAB, help="Raw receipts from the first cluster"
    )
    p.add_argument(
        "--multi-node", type=Path, default=LAB, help="Raw receipts from the node interruption tests"
    )
    p.add_argument("--check-dashboard", action="store_true")
    a = p.parse_args()
    data = extract(a.single_node, a.multi_node) if a.capture else saved()
    report = summary(data)
    if a.capture:
        a.capture.mkdir()
        (a.capture / PACK.name).write_bytes(gzip.compress(encode(data), compresslevel=9, mtime=0))
        (a.capture / "summary.json").write_bytes(encode(report) + b"\n")
    else:
        check(
            json.loads((RESULT / "summary.json").read_bytes()) == report, "wrong reviewed summary"
        )
    if a.check_dashboard:
        check(json.loads(DASHBOARD.read_bytes())["platforms"] == report, "wrong dashboard values")
    print(
        report["matched"],
        "indexed answers, 14 fault checks and two node interruptions verified. Object writes 0.",
    )


if __name__ == "__main__":
    main()
