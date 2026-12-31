"""Validate the direct container trial against independent, archived R2 evidence."""

import json
from functools import cache
from itertools import product
from math import ceil, isfinite
from random import Random
from statistics import median

from evidence import RESULT, check, hexword, validate_row
from cases import CASES
from merge_evidence import check_limits

# Delay and throughput are deliberate lab conditions, never a claim about R2.
MODES = {
    "local": ("mirror", 0, 0, 20),
    "delay": ("mirror", 25, 0, 5),
    "shared": ("mirror", 25, 32, 5),
    "r2": ("r2", 0, 0, 3),
}
QUERIES = ("absent", "rare", "selective")
ENGINES = ("zero", "duckdb")
WIDTHS = (1, 2, 4)
# Digests of the reviewed pin, including the storage mode. The fixture
# builder independently compares every field apart from that one flag.
PINS = dict(
    mirror="dcce381cfa027c0216dee2578eb02dc22547e88f9426c67b0f5ddf356a52e19a",
    r2="6621b44b1f9682ad35ab30d28c53d928b52fcbdec02be92d485bd16676e67d5c",
)


def schedule(mode):
    random = Random(141217)
    # Warm local deployments once per engine, alternating pairs thereafter.
    # Real R2 uses no extra warmups. Small sample, never quote a live p95.
    if mode != "r2":
        yield 0, "rare", 4, ENGINES
        yield 0, "selective", 4, ENGINES[::-1]
    for rep in range(1, MODES[mode][-1] + 1):
        cells = list(product(QUERIES, WIDTHS))
        random.shuffle(cells)
        for key, count in cells:
            yield rep, key, count, ENGINES if (rep + (count == 2)) % 2 else ENGINES[::-1]


@cache
def archive():
    prev = json.loads((RESULT.parent / "elastic/measurements.json").read_bytes())
    rows = {
        (r["case"], r["engine"]): r
        for r in prev["trials"]
        if r["case"] in QUERIES and not r["scan"]
    }
    ref = dict(duckdb="2.0.1", files=45, cases={q: rows[q, "zero"]["answer"] for q in QUERIES})
    return rows, {"cell": ref}


def inspect_nodes(n, target, delay=0, rate=0, *, require_peak=True):
    check((n["target"], n["delay_ms"], n["mib_s"]) == (target, delay, rate), "deployment changed")
    check_limits(n["before"], 256, True)
    check(
        n["after"] == n["before"] and n["boot_ns"] >= n["driver_ns"] > 0,
        "pool changed during trial",
    )
    if require_peak or "peak_kib" in n:
        peaks = n.get("peak_kib", [])
        check(
            len(peaks) == 5 and all(type(x) is int and 0 < x <= 256 * 1024 for x in peaks),
            "missing or excessive peak memory",
        )


def host_range(items):
    samples = [item["host"] for item in items]
    check(
        samples
        and len({s["cpus"] for s in samples}) == 1
        and all(
            set(s) == {"cpus", "free_gib", "load1"}
            and s["cpus"] > 0
            and s["free_gib"] > 0
            and isfinite(s["load1"])
            and s["load1"] >= 0
            for s in samples
        ),
        "missing host observations",
    )
    load = [s["load1"] for s in samples]
    return dict(
        cpus=samples[0]["cpus"],
        minimum=min(load),
        maximum=max(load),
        median=round(median(load), 2),
        free_gib=min(s["free_gib"] for s in samples),
    )


def metrics(samples):
    def mid(key):
        return round(median(key(r) for r in samples))

    ns = sorted(r["ns"] for r in samples)
    n = len(ns)
    first = samples[0]
    ask = mid(lambda r: r["rpc"].get("request_bytes", 0))
    reply = mid(lambda r: r["rpc"].get("response_bytes", 0))
    body = first["index_bytes"] + first["data_bytes"]
    return dict(
        engine=first["engine"],
        workers=first["readers"],
        runs=n,
        ms=round(median(ns) / 1e6, 2),
        p95=round(ns[ceil(0.95 * n) - 1] / 1e6, 2) if n >= 20 else None,
        qps=round(n * 1e9 / sum(ns), 3),
        index=first["index_bytes"],
        parquet=first["data_bytes"],
        gets=first["index_gets"] + first["data_gets"],
        csv=first["result"]["bytes"],
        request=ask,
        reply=reply,
        bodyRatio=round((body + ask + reply) / body, 5),
        waves=mid(lambda r: r["waves_ns"] / 1e6),
        plan=mid(lambda r: r["selection_ns"] / 1e6),
        worker=mid(lambda r: r["rpc"].get("worker_ns", 0) / 1e6),
        read=mid(lambda r: r["rpc"].get("span_ns", 0) / 1e6),
        feed=mid(lambda r: r["feed_ns"] / 1e6),
        finish=mid(lambda r: r["finish_ns"] / 1e6),
    )


def verify(data):
    mode = data["mode"]
    target, delay, rate, reps = MODES[mode]
    # The initial three local captures recorded cgroup limits and OOM
    # counters before/after. Peak metering arrived in the next study.
    inspect_nodes(data["nodes"], target, delay, rate, require_peak=target == "r2")
    old, refs = archive()
    shared = data["shared"]
    check(
        len(shared) == 9 and {s["snapshot"] for s in shared.values()} == {PINS[target]},
        "changed pin",
    )
    trials, unique, pieces = {}, set(), {}
    expected = [(rep, k, w, e) for rep, k, w, pair in schedule(mode) if rep for e in pair]
    check(len(data["rows"]) == len(expected), "incomplete schedule")
    for r, (rep, k, w, e) in zip(data["rows"], expected, strict=True):
        spec = shared[f"{k}/{w}"]
        hexword(spec["snapshot"])
        check(
            spec["sql"] == CASES[k].sql
            and spec["codec"] == "zlib1"
            and spec["options"]
            == dict(
                scan=False,
                groups=8192,
                scratch_mib=48,
                data_mib=128,
                reads=64,
                index_mib=2,
                index_gets=32,
                index_window=4,
                cache_pages=8,
                workers=6,
                frame=8,
                result_mib=64,
                stage_mib=4096,
                data_cache_mib=0,
                prefetch_files=False,
            )
            and spec["pool"]
            == dict(readers=w, batch_files=2, attempts=3, partial_mib=8, exchange_mib=512),
            "mismatched budget",
        )
        check(
            (r["rep"], r["query"], r["readers"], r["engine"]) == (rep, k, w, e)
            and r["dataset"] == "cell"
            and r["handoff"] == "direct"
            and r["spec_id"] not in unique,
            "trial out of order",
        )
        unique.add(r["spec_id"])
        validate_row(r, refs, runtimes=("container",))
        base = old[k, e]
        for field in (
            "plan_sha",
            "tasks",
            "files",
            "groups",
            "batch",
            "index_bytes",
            "index_gets",
            "data_bytes",
            "data_gets",
            "partial_bytes",
        ):
            check(r[field] == base[field], "changed coverage " + field)
        check(pieces.setdefault((k, e), r["partial_sha"]) == r["partial_sha"], "changed partials")
        size = r["sizing"]
        check(
            size["policy"] == "fixed"
            and size["fixed"] == w
            and size["peak_readers"] == min(w, r["tasks"])
            and size["attempts"] == r["launched"]
            and r["rpc"].get("peak_calls", 0) <= w,
            "different scheduling limits",
        )
        check(not r["retries"], "separate retries before quoting clean latency")
        trials.setdefault((k, e, w), []).append(r)
    result = {k: [metrics(trials[k, e, w]) for e, w in product(ENGINES, WIDTHS)] for k in QUERIES}
    return dict(
        result,
        count=len(unique),
        boot=round(data["nodes"]["boot_ns"] / 1e6),
        gets=sum(x["index_gets"] + x["data_gets"] for x in data["rows"]),
        bytes=sum(x["index_bytes"] + x["data_bytes"] for x in data["rows"]),
    )
