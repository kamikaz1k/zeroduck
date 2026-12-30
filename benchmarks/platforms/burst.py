"""Lambda RIE cold and warm sessions on 128 synthetic file occurrences."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor

from fleet import disk
from lab import LAB, prepare, stop_lambda
from r2_pages import check, encode
from trials import once, scenario

WIDTHS = (1, 4, 16)


def fresh(n):
    disk()
    with ThreadPoolExecutor(4) as p:
        list(p.map(stop_lambda, range(16)))
    start = time.monotonic_ns()
    prepare("lambda", n)
    return time.monotonic_ns() - start


def stream(sessions, warm):
    for i in range(sessions):
        for n in WIDTHS if i % 2 == 0 else WIDTHS[::-1]:
            for engine in ["zero", "duckdb"] if i % 2 == 0 else ["duckdb", "zero"]:
                yield i, n, engine, warm


def bursts(sessions=3, warm=7):
    path = LAB / "bursts.jsonl"
    previous = (
        [json.loads(line) for line in path.read_bytes().splitlines()] if path.exists() else []
    )
    for pos, (i, n, engine, count) in enumerate(stream(sessions, warm)):
        if pos < len(previous):
            check([i, n, engine, count] == previous[pos]["block"], "changed burst schedule")
            continue
        launch = fresh(n)
        spec, answer = scenario("repeated", "long", engine, n, batch=8)
        rows = []
        for j in range(count + 1):
            r = once("lambda", "repeated", "long", spec, answer)
            check(
                r["rpc"]["instances"] == n and r["tasks"] == 16 and r["data_gets"] >= 128,
                "not distinct workers",
            )
            check(
                not r["retries"] and (n != 16 or r["rpc"]["peak_calls"] > 8),
                "unplanned retry or serial burst",
            )
            rows.append(r)
        with path.open("ab") as f:
            f.write(
                encode({"block": [i, n, engine, count], "launch_ns": launch, "rows": rows}) + b"\n"
            )
        print(
            i,
            n,
            engine,
            "launch",
            round(launch / 1e6),
            "first",
            round(rows[0]["ns"] / 1e6),
            "warm",
            [round(r["ns"] / 1e6) for r in rows[1:]],
            flush=True,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sessions", type=int, default=3)
    p.add_argument("--warm", type=int, default=7)
    a = p.parse_args()
    bursts(a.sessions, a.warm)
