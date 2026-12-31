"""Audit S19 trial data against the original synthetic fixture and common limits."""

import gzip
import json
import sys
from functools import cache
from math import ceil
from pathlib import Path
from statistics import median

from evidence import HERE, RESULT, MIB, check, digest, hexword, integer, saved, validate_row
from cases import CASES

CELLS = [
    (engine, cap, codec)
    for engine, cap in (("zero", 8192), ("zero", 131072), ("duckdb", 131072))
    for codec in ("zlib1", "raw")
]


def check_limits(state, driver, uniform):
    hexword(state["ids"])
    control = digest((HERE.parent / "scatter/duck_control.py").read_bytes())

    def limit(cpu, ram, tmp):
        return dict(cpu=cpu, ram=ram*MIB, swap=0, tmp=tmp*MIB, oom=0, control=control)

    want = [limit(1, 640, 340)] * 4
    if uniform:
        want = [limit(1, 256, 340)] * 5
    elif driver:
        want.append(limit(2, driver, 600))
    check(state["limits"] == want, "different cgroup, spill mount or control")


@cache
def reference():
    original = saved()
    baseline = {
        r["engine"]: r for r in original["portable"]
        if r["dataset"] == "million" and r["runtime"] == "lambda"
    }
    return original["references"], baseline


def check_row(r):
    refs, baseline = reference()
    validate_row(r, refs)
    check(
        r["dataset"] == "million" and r["runtime"] == "lambda" and r["query"] == "distinct"
        and r["handoff"] == "direct" and not r["retries"]
        and r["rpc"]["instances"] == r["rpc"]["peak_calls"] == 4,
        "unexpected execution",
    )
    b = baseline[r["engine"]]
    for name in (
        "result", "plan_sha", "partial_sha", "partial_bytes", "data_gets", "data_bytes",
        "index_gets", "index_bytes", "tasks", "files", "groups", "batch", "readers",
    ):
        check(r[name] == b[name], "different workload " + name)
    check(
        integer(r["final_system_us"]) + integer(r["final_user_us"]) == r["final_cpu_us"] > 0,
        "merger CPU",
    )
    # All raw trial replies contain base64 of the entire verified partial.
    # The two compressed fixtures are much smaller even after JSON framing.
    wire = r["rpc"]["response_bytes"]
    check(
        wire >= (r["partial_bytes"] * 4) // 3 if r["codec"] == "raw" else wire < r["partial_bytes"],
        "wrong codec label",
    )
    if r["engine"] == "zero":
        check(
            integer(r["final_scratch"]) <= 48 * MIB and integer(r["worker_scratch"]) <= 48 * MIB,
            "spill cap",
        )
        check(
            (r["worker_runs"], r["final_runs"]) == ((144, 129) if r["cap"] == 8192 else (0, 9)),
            "group setting does not match spill counters",
        )


def cell(r):
    return r["engine"], r["cap"], r["codec"]


def verify(data):
    driver = data["driver"]
    check((data["target"], driver) in (("bridge", 0), ("linux", 960), ("linux", 256), ("uniform", 256)), "target")
    check_limits(data["before"], driver, data["target"] == "uniform")
    check(data["after"] == data["before"], "pool changed during trial")
    s = data["shared"]
    hexword(s["snapshot"])
    check(
        s["sql"] == CASES["full-output"].sql
        and s["options"] == dict(
            scan=False, scratch_mib=48, data_mib=8192, reads=65536, index_mib=256,
            index_gets=16384, index_window=4, cache_pages=8, workers=6, frame=8,
            result_mib=64, stage_mib=4096, data_cache_mib=0, prefetch_files=False,
        )
        and s["pool"] == dict(
            readers=4, batch_files=1, attempts=3, partial_mib=8, exchange_mib=512,
        ),
        "changed query or budget",
    )
    check(len(data["blocks"]) == integer(data["repeats"], 1, 100), "missing repetitions")
    rows = {key: [] for key in CELLS}
    seen = set()
    for block in data["blocks"]:
        check(sorted(map(cell, block)) == sorted(CELLS), "missing or repeated comparison")
        for r in block:
            check_row(r)
            check(r["spec_id"] not in seen, "reused trial")
            seen.add(r["spec_id"])
            rows[cell(r)].append(r)
    return rows


def metrics(samples):
    elapsed = sorted(r["ns"] for r in samples)
    n = len(samples)
    return dict(
        ms=round(median(elapsed) / 1e6),
        p95=round(elapsed[ceil(.95 * n) - 1] / 1e6) if n >= 20 else None,
        waves=round(median(r["waves_ns"] for r in samples) / 1e6),
        feed=round(median(r["feed_ns"] for r in samples) / 1e6),
        finish=round(median(r["finish_ns"] for r in samples) / 1e6),
        cpu=round(median(r["final_cpu_us"] for r in samples) / 1e3),
        workers=round(median(r["worker_cpu_us"] for r in samples) / 1e3),
        mb=round(median(r["rpc"]["response_bytes"] for r in samples) / 1e6, 2),
    )


def report(data):
    rows = verify(data)
    print(data["target"], data["driver"], data["repeats"], "paired blocks")
    print("engine cap codec | median p95 waves feed finish CPU(ms) worker-CPU(ms) response(MB)")
    for key, samples in rows.items():
        print(*key, "|", *metrics(samples).values())


def load(path):
    with gzip.open(path, "rb") as f:
        buf = f.read(4 * MIB + 1)
    check(len(buf) <= 4 * MIB, "excessive trial data")
    return json.loads(buf)


def pipe_metrics(blocks):
    _, baseline = reference()
    sizes = sorted([0] + [r["partial_bytes"] for r in baseline.values()])
    check(0 < len(blocks) <= 100, "missing pipe probes")
    for b in blocks:
        check(sorted(r["size"] for r in b) == sizes, "unmatched pipe probes")
        for r in b:
            check(integer(r["ns"]) >= integer(r["send_ns"]) > 0, "invalid pipe timing")
            integer(r["cpu_us"])
    result = []
    for size in sizes:
        rows = [r for b in blocks for r in b if r["size"] == size]
        result.append(dict(
            size=size,
            send=round(median(r["send_ns"] for r in rows) / 1e6, 2),
            total=round(median(r["ns"] for r in rows) / 1e6, 2),
            cpu=round(median(r["cpu_us"] for r in rows) / 1e3, 2),
        ))
    return result


def pipe_report(blocks):
    for row in pipe_metrics(blocks):
        print("pipe bytes, send ms, total ms, guest CPU ms", *row.values())


def published():
    summary = {}
    shared = None
    for name, target, driver, count in (
        ("uniform", "uniform", 256, 20),
        ("tight", "linux", 256, 20),
        ("linux", "linux", 960, 20),
        ("bridge", "bridge", 0, 10),
    ):
        data = load(RESULT / f"merge-{name}.json.gz")
        rows = verify(data)
        check(
            (data["target"], data["driver"], data["repeats"]) == (target, driver, count),
            "mismatched comparison",
        )
        shared = shared or data["shared"]
        check(shared == data["shared"], "changed snapshot or limits across comparisons")
        summary[name] = {
            f"{e}-{cap}-{codec}": metrics(samples)
            for (e, cap, codec), samples in rows.items()
        }
    probes = json.loads((RESULT / "merge-pipe.json").read_bytes())
    check(len(probes) == 10, "missing pipe block")
    summary["pipe"] = pipe_metrics(probes)
    return summary


if __name__ == "__main__":
    if not sys.argv[1:]:
        print(json.dumps(published(), indent=2))
    for filename in sys.argv[1:]:
        if filename.endswith(".json"):
            pipe_report(json.loads(Path(filename).read_bytes()))
        else:
            report(load(Path(filename)))
