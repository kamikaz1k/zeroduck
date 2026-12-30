"""Interleave cold queries with fresh host processes and fresh SQL readers."""

import argparse
import json
import subprocess
import sys
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from time import monotonic_ns as clock

from query import Options
from r2_pages import check, encode, read_ticket, write_ticket
from r2_stream_store import binding


@contextmanager
def session(pin, data=None):
    t = read_ticket(pin)
    if t["mode"] == "R2":
        with binding(t["run"]) as remote:
            e = remote.w.ep
            yield dict(pin=str(pin), endpoint=dict(port=e.port, mode=e.mode, headers=e.headers))
    else:
        yield dict(pin=str(pin), folder=str(pin.parent / "objects"), data=str(data) if data else None)


def trial(config, sql, opts, timeout=1800):
    start = clock()
    args = encode(dict(config, sql=sql, options=asdict(opts)))
    proc = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).with_name("run_one.py"))],
        input=args,
        stdout=subprocess.PIPE,
        timeout=timeout,
        check=True,
    )
    elapsed = clock() - start
    out = json.loads(proc.stdout)
    out["external_ns"] = elapsed
    if "http" in out:
        check(
            out["http"].get("index_bytes", 0) >= out["index_bytes"]
            and out["http"].get("data_bytes", 0) >= out.get("data_bytes", 0),
            "transport bytes differ",
        )
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pin", type=Path, required=True)
    p.add_argument("--data", type=Path)
    p.add_argument("--oracle", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--runs", type=int, default=1)
    p.add_argument("--first-rep", type=int, default=1)
    p.add_argument("--groups", type=int, default=8)
    p.add_argument("--reverse", action="store_true")
    p.add_argument("--data-cache-mib", type=int, default=0)
    p.add_argument("--reads", type=int, default=65536)
    p.add_argument("--data-mib", type=int, default=8192)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--frame", type=int, default=8)
    p.add_argument("--index-window", type=int, default=1)
    p.add_argument("--prefetch-files", action="store_true")
    p.add_argument("--configs", nargs="+", choices=["zi", "di", "zs", "ds"], default=["zi", "di"])
    p.add_argument("--cases", nargs="+", required=True)
    a = p.parse_args()
    reference = json.loads(a.oracle.read_text())
    opts = Options(
        groups=a.groups,
        workers=a.workers,
        frame=a.frame,
        index_window=a.index_window,
        prefetch_files=a.prefetch_files,
        data_cache_mib=a.data_cache_mib,
        reads=a.reads,
        data_mib=a.data_mib,
    )
    a.out.mkdir(exist_ok=False, parents=True)
    with session(a.pin, a.data) as conn:
        check(a.runs > 0 and a.first_rep > 0, "invalid repetition count")
        for j in range(a.first_rep - 1, a.first_rep - 1 + a.runs):
            for k, name in enumerate(a.cases):
                control = reference["cases"][name]
                order = list(a.configs)
                if (k + j + a.reverse) % 2:
                    order.reverse()
                previous = {}
                for tag in order:
                    option = replace(opts, engine="zero" if tag[0] == "z" else "duckdb", scan=tag[1] == "s")
                    print("start", name, j + 1, tag, flush=True)
                    row = trial(conn, control["sql"], option)
                    check(row["answer"] == control["answer"], "whole-table DuckDB differential")
                    check(row["inventory"] == reference["files"], "different inventory")
                    if row["scan"]:
                        check(row["files"] == row["inventory"], "incomplete full scan")
                    signature = [
                        row[x]
                        for x in (
                            "files",
                            "groups",
                            "plan_sha",
                            "index_bytes",
                            "index_gets",
                            "data_bytes",
                            "data_gets",
                        )
                    ]
                    check(
                        previous.setdefault(tag[1], signature) == signature, "different matched selection"
                    )
                    write_ticket(
                        a.out / f"{name}-{j + 1}-{tag}.json", dict(row, case=name, rep=j + 1, tag=tag)
                    )
                    print(
                        name,
                        j + 1,
                        tag,
                        "%.3fs" % (row["ns"] / 1e9),
                        "%.3f MB" % (row["data_bytes"] / 1e6),
                        row["host_kib"],
                        row["sql"]["rss_kib"],
                        row.get("stats", {}).get("runs"),
                        flush=True,
                    )


if __name__ == "__main__":
    main()
