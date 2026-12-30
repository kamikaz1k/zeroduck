"""Compare optional disk reservations with the in-memory pool. Offline by default."""

import argparse
import gzip
import json
import math
from itertools import permutations, product
from pathlib import Path
from statistics import median

from evidence import DASHBOARD, RESULT, check, encode, integer, saved

REPEATS = 20
RUNS = list(product(("lambda", "pod"), ("zero", "duckdb")))
COST = {"data_bytes": 78818, "data_gets": 14, "index_gets": 15, "index_bytes": 9144, "puts": 0}
QUERIES = [("pin1", "winner"), ("pin2", "winner"), ("pin1", "missing"), ("pin2", "sum")]
COUNTS = [
    (12, [15, 9144], [14, 78818]),
    (12, [15, 9164], [14, 78935]),
    (3, [10, 5356], [3, 76307]),
    (12, [15, 9164], [14, 78935]),
]
NAMES = ("memory", "serial", "group")
ARCHIVE = RESULT / "ledger.json.gz"


def capture():
    from native_lab import coordinator
    from trials import scenario

    results = {"serial": {}, "group": {}, "mix": {}}
    with coordinator(2, retained=True) as driver:
        for runtime, engine in RUNS:
            spec, answer = scenario("pin1", "winner", engine, 2, batch=1)
            key = runtime + "-" + engine
            print("Checking", key, flush=True)
            for mode in ("serial", "group"):
                results[mode][key] = driver.mix(
                    {
                        "budget": spec,
                        "runtime": runtime,
                        "answer": answer,
                        "repeat": REPEATS,
                        "serial": mode == "serial",
                    }
                )
            pairs = [scenario(data, query, engine, 2, batch=1) for data, query in QUERIES]
            results["mix"][key] = driver.mix({"budget_mix": pairs, "runtime": runtime})
    return results


def quant(rows):
    values = sorted(rows)
    return {
        "median": round(median(values) / 1e6, 2),
        "p95": round(values[math.ceil(len(values) * 0.95) - 1] / 1e6, 2),
    }


def audit(samples, ref, serial):
    check(set(samples) == {a + "-" + b for a, b in RUNS}, "missing ledger study")
    report = {}
    for key, t in samples.items():

        def result(row, disk, peak):
            check(
                row["answer"] == ref and all(row[k] == v for k, v in COST.items()),
                "different read or result",
            )
            check(
                integer(row["peak"], 1, peak)
                and (integer(row["local_writes"], 1, 39) if disk else row["local_writes"] == 0)
                and (
                    0 < integer(row["local_bytes"]) <= 39 * 16384
                    if disk
                    else row["local_bytes"] == 0
                ),
                "lost local reserve or release",
            )
            check(
                integer(row["ns"], 1)
                and integer(row["handler_ns"], 1)
                and integer(row["traffic"], COST["data_bytes"] + COST["index_bytes"] + 1),
                "missing timer",
            )

        before = t["before"]
        charged = before["charged"]
        check(
            (before["worker_bytes"], before["worker_gets"]) == (75744, 2)
            and charged["calls"] == 1
            and charged["held_slots"] == charged["held_bytes"] == 0
            and 75744 < charged["bytes"] <= 75744 + 9144
            and 2 < charged["gets"] <= 17,
            "wrong interrupted task",
        )
        first = t["restored"]
        check(first == dict(charged, held_slots=1, held_bytes=75744), "lost restart reservations")
        check(integer(t["reloaded_ns"], 1) and integer(t["footprint"], 1, 1024), "unbounded ledger")
        result(t["recovery"], True, 1)
        used = t["used"]
        check(
            used == dict(first, calls=13, bytes=first["bytes"] + 87962, gets=first["gets"] + 29),
            "recovered read budget differs",
        )
        blocked = t["blocked"]
        check(
            blocked == dict(used, bytes=blocked["bytes"], gets=blocked["gets"])
            and 0 < blocked["bytes"] - used["bytes"] <= 9144
            and 0 < blocked["gets"] - used["gets"] <= 15,
            "reused spent allowance",
        )
        trials = t["paired"]
        check(len(trials) == REPEATS, "missing disk comparison")
        for i, pair in enumerate(trials):
            check(pair["first"] == ("retained" if i % 2 else "memory"), "changed order")
            for name in ("memory", "retained"):
                result(pair[name], name == "retained", 2)
            if serial:
                check(pair["retained"]["local_writes"] == 39, "lost serial reserve")
        report[key] = {
            "reps": REPEATS,
            "resumeMs": round(t["reloaded_ns"] / 1e6, 2),
            "retryMs": round(t["recovery"]["ns"] / 1e6, 2),
            "planned": used,
            "first": first,
            "stopped": blocked,
            "footprint": t["footprint"],
            "updates": median(p["retained"]["local_writes"] for p in trials),
            "payload": round(median(p["retained"]["local_bytes"] for p in trials)),
            "memory": quant(p["memory"]["ns"] for p in trials),
            "retained": quant(p["retained"]["ns"] for p in trials),
            "extra": quant(p["retained"]["ns"] - p["memory"]["ns"] for p in trials),
        }
    return report


def review(raw):
    refs = saved()["references"]
    answers = [refs[d]["cases"][q]["sha"] for d, q in QUERIES]
    check(set(raw) == {"serial", "group", "mix"}, "incomplete ledger protocol")
    before = audit(raw["serial"], answers[0], True)
    table = audit(raw["group"], answers[0], False)
    check(set(raw["mix"]) == set(table), "incomplete shared ledger")
    orders = list(permutations(NAMES)) * 2
    gets = sum(idx[0] + data[0] for _, idx, data in COUNTS)
    size = sum(idx[1] + data[1] for _, idx, data in COUNTS)
    calls = sum(n for n, _, _ in COUNTS)
    changes = sum(idx[0] for _, idx, _ in COUNTS) + calls * 2
    for key, item in raw["mix"].items():
        summary = table[key]
        summary["serial"] = before[key]
        final = item["final"]
        n = len(orders) + 1  # Initial warm-up includes one batch per policy.
        check(
            final
            == {
                "gets": n * gets,
                "bytes": n * size,
                "calls": n * calls,
                "held_slots": 0,
                "held_bytes": 0,
            },
            "ledger totals changed",
        )
        check(len(orders) == len(item["samples"]), "missing order")
        groups = {k: [] for k in NAMES}
        for trial, order in zip(item["samples"], orders, strict=True):
            check(tuple(r["order"] for r in trial) == order, "out-of-order ledger comparison")
            for batch in trial:
                mode = batch["order"]
                count = integer(batch["updates"], 0, changes)
                expected = {"memory": 0, "serial": changes, "group": max(1, count)}[mode]
                check(
                    count == expected and len(batch["rows"]) == len(answers),
                    "missing durable update",
                )
                for r, oracle, expected in zip(batch["rows"], answers, COUNTS, strict=True):
                    check(
                        (r["tasks"], r["index"], r["data"]) == expected
                        and r["puts"] == 0
                        and oracle == r["hash"],
                        "different traffic or aggregate",
                    )
                    integer(r["ns"], 1, integer(batch["ns"], 1))
                groups[mode].append(batch)
        summary["mix"] = {
            k: {
                "updates": median(r["updates"] for r in rows),
                "ms": round(median(r["ns"] for r in rows) / 1e6, 2),
            }
            for k, rows in groups.items()
        }
        summary["wins"] = sum(
            g["ns"] < s["ns"] for g, s in zip(groups["group"], groups["serial"], strict=True)
        )
    return table


def load(path=ARCHIVE):
    with gzip.open(path, "rb") as stream:
        body = stream.read((1 << 20) + 1)
    check(len(body) <= 1 << 20, "ledger archive too large")
    return json.loads(body)


def published():
    first = review(load())
    repeat = review(load(RESULT / "ledger-repeat.json.gz"))
    for key, row in first.items():
        second = repeat[key]
        row["repeat"] = {
            "wins": second["wins"],
            "mix": second["mix"],
            "extra": second["extra"]["median"],
        }
    return first


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--check-dashboard", action="store_true")
    args = parser.parse_args()
    if args.capture:
        check(not args.capture.exists() and not args.check_dashboard, "choose a fresh output")
        measurements = capture()
        table = review(measurements)
        with args.capture.open("xb") as f:
            f.write(gzip.compress(encode(measurements) + b"\n", mtime=0))
    else:
        table = published()
    if args.check_dashboard:
        check(json.loads(DASHBOARD.read_bytes())["ledger"] == table, "dashboard ledger drift")
    print(json.dumps(table, sort_keys=True, indent=2))
