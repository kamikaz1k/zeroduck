"""Measure a fresh query process including intermediate high-water marks.
Sample the fixed host service tree separately. No paths or binding secrets are saved.
"""

import json
import os
import selectors
import subprocess
import sys
import time
from argparse import ArgumentParser
from collections import deque
from dataclasses import asdict
from pathlib import Path

from bench import session
from query import Options
from r2_pages import check, encode, write_ticket
from summary import distinct_row, verified_trace


def host_tree():
    # Process names and argv are intentionally excluded, even in memory.
    table = subprocess.check_output(["ps", "-axo", "pid=,ppid=,rss="])
    kids = {}
    size = {}
    for row in table.splitlines():
        pid, parent, rss = map(int, row.split())
        kids.setdefault(parent, []).append(pid)
        size[pid] = rss
    queue = deque([os.getpid()])
    total = 0
    while queue:
        pid = queue.popleft()
        total += size.get(pid, 0)
        queue.extend(kids.get(pid, ()))
    return total


def trace(config, sql, opts, report, *, spool=False):
    cfg = encode(dict(config, sql=sql, options=asdict(opts), trace=True, spool=spool))
    start = time.monotonic_ns()
    samples = []
    peak = 0
    checks = 0
    out = None
    with subprocess.Popen(
        [sys.executable, "-B", str(Path(__file__).with_name("run_one.py"))],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        bufsize=0,
    ) as proc:
        try:
            check(proc.stdin.write(cfg) == len(cfg), "short configuration")
            proc.stdin.close()
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout, selectors.EVENT_READ)
                buf = bytearray()
                while True:
                    if (time.monotonic_ns() - start) > 5 * 3600 * 10**9:
                        raise TimeoutError("reader deadline")
                    current = host_tree()
                    peak = max(current, peak)
                    checks += 1
                    if not sel.select(5):
                        continue
                    block = os.read(proc.stdout.fileno(), 16384)
                    if not block:
                        break
                    buf.extend(block)
                    check(len(buf) <= 32768, "invalid profile line")
                    while b"\n" in buf:
                        raw, _, buf = buf.partition(b"\n")
                        item = json.loads(raw)
                        check(out is None, "unexpected final message")
                        if "progress" in item:
                            point = dict(item["progress"], tree_kib=current)
                            # Keep profiling bounded without imposing a query
                            # limit when an unusually large scan reports often.
                            if len(samples) == 128:
                                samples = samples[::2]
                            samples.append(point)
                            report(point)
                        else:
                            out = item
            check(proc.wait(timeout=30) == 0 and out and not buf, "incomplete trace")
        finally:
            if proc.poll() is None:
                proc.terminate()
    out.update(
        samples=samples, sampled_tree_kib=peak, samples_tree=checks, external_ns=time.monotonic_ns() - start
    )
    return out


def main():
    p = ArgumentParser(description=__doc__)
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--area", type=Path, help="generated scale model")
    src.add_argument("--pin", type=Path, help="physical snapshot receipt")
    p.add_argument("--oracle", type=Path, help="reference result file for the pin")
    p.add_argument("--case", default="dense")
    p.add_argument("--groups", type=int, default=4)
    p.add_argument("--frame", type=int, default=64)
    p.add_argument("--index-window", type=int, default=1)
    p.add_argument("--engine", choices=["zero", "duckdb", "duckbatch"], default="zero")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--live", action="store_true")
    p.add_argument("--spool", action="store_true", help="also write and verify the full CSV on disk")
    p.add_argument("--prefetch-files", action="store_true")
    a = p.parse_args()
    check(not a.out.exists(), "use new trace destination")
    if a.pin and not a.oracle:
        p.error("the physical pin needs --oracle")
    if a.live:
        if a.engine == "duckdb":
            p.error("live tracing requires a streaming engine")
        if a.case == "distinct":
            if not (a.pin and a.spool and a.groups == 128):
                p.error("live distinct tracing expects a physical pin, CSV spool and 128 keys")
        elif (
            not a.area
            or a.case not in ("dense", "dense-groups")
            or (a.case == "dense-groups" and (a.engine != "zero" or a.groups != 1))
        ):
            p.error("unsupported live trace")
    ref = json.loads((a.oracle or a.area / "reference.json").read_text())
    cfg = ref["cases"][a.case]
    if a.live:
        check(ref["files"] == (4097 if a.case == "distinct" else 1953125), "dashboard input size")
    slot = {
        "dense": "trace" if a.engine == "zero" else "control",
        "dense-groups": "spill",
        "distinct": "unique" if a.engine == "zero" else "uniqueControl",
    }.get(a.case)
    if slot and a.prefetch_files:
        slot += "Ranges"
    opts = Options(
        engine=a.engine,
        groups=a.groups,
        frame=a.frame,
        index_window=a.index_window,
        prefetch_files=a.prefetch_files,
        data_cache_mib=int(bool(a.area)),
        reads=max(65536, 4 * ref["files"]),
        data_mib=32768,
    )

    def observe(row):
        if a.area and row["files"] < 1000 and row["files"] != 1:
            return
        print(
            "staged",
            row["files"],
            "files",
            row["host_kib"],
            "KiB",
            row["index_gets"],
            "index reads",
            flush=True,
        )
        if a.live:
            import live

            s = live.status()
            s["remoteStream"][slot] = dict(row, total=ref["files"], active=True)
            live.write(live.STATE, s)

    with session(a.pin or a.area / "pin") as conn:
        out = trace(conn, cfg["sql"], opts, observe, spool=a.spool)
    check(out["answer"] == cfg["answer"] and out["inventory"] == ref["files"], "bad reference")
    if a.spool:
        check(out["spool_verified"], "missing CSV verification")
    if a.case == "distinct":
        check(
            out["physical"]
            and out["plan_sha"] == ref["plan_sha"]
            and out["data_gets"] == out["files"] == out["inventory"]
            and not out["cache_hits"],
            "incorrect physical stream",
        )
    if a.engine != "duckdb":
        check(out["stats"]["consumed"] == max(1, out["files"]), "wrong consumption")
    if a.case in ("dense", "dense-groups"):
        check(out["files"] == ref["files"] and out["groups"] == 4 * ref["files"], "missing logical files")
        if "dense_sha" in ref:
            check(out["plan_sha"] == ref["dense_sha"], "file or group mask order")
    out.update(case=a.case, tag={"zero": "zi", "duckdb": "di", "duckbatch": "bi"}[a.engine], rep=1)
    write_ticket(a.out, out)
    if a.live:
        import live

        state = live.status()
        if a.case == "distinct":
            state["remoteStream"][slot] = distinct_row(out)
        elif a.case == "dense":
            state["remoteStream"][slot] = verified_trace(out)
        else:
            state["remoteStream"]["spill"] = dict(
                s=round(out["ns"] / 1e9, 2), host=out["host_kib"], sql=out["sql"]["rss_kib"], **out["stats"]
            )
        live.write(live.STATE, state)
    print(
        "verified", out["files"], out["groups"], out["host_kib"], out["sampled_tree_kib"], out["ns"] / 1e9
    )


if __name__ == "__main__":
    main()
