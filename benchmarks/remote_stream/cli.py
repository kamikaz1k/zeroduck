"""Query an immutable pin. Run after the guest setup in README.md."""

import argparse
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryFile

from query import Options, run
from r2_pages import Local, check, read_ticket
from r2_stream_store import binding


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pin", type=Path, required=True)
    p.add_argument("--require-r2", action="store_true", help="reject local replay pins")
    p.add_argument("--data", type=Path, help="only for local replay")
    p.add_argument(
        "--iceberg",
        type=Path,
        help="local digest-named data directory for the streaming writer",
    )
    p.add_argument("--sql", "-q", required=True)
    p.add_argument("--engine", choices=["zero", "duckdb", "plan"], default="zero")
    p.add_argument("--scan", action="store_true")
    p.add_argument(
        "--plan-only",
        action="store_true",
        help="report selected ranges without reading data",
    )
    p.add_argument(
        "--prefetch-files",
        action="store_true",
        help="let range workers cross file boundaries inside an approved frame",
    )
    p.add_argument("--stats", action="store_true")
    for name, default in vars(Options()).items():
        if type(default) is int:
            p.add_argument("--" + name.replace("_", "-"), type=int, default=default)
    a = p.parse_args()
    if a.plan_only:
        if a.engine == "duckdb":
            p.error("--plan-only uses the ZeroDuck range planner")
        a.engine = "plan"
    opts = Options(**{name: getattr(a, name) for name in vars(Options())})
    pin = read_ticket(a.pin)
    if a.iceberg is not None and (a.data is not None or pin["mode"] != "disk"):
        p.error("--iceberg requires a local writer pin and replaces --data")
    if a.require_r2 and (pin["mode"] != "R2" or a.data is not None):
        p.error("expected a private R2 receipt")
    with TemporaryFile() as out:
        if pin["mode"] == "R2":
            with binding(pin["run"], index_only=opts.engine == "plan") as w:
                metrics = run(w, pin, a.sql, opts, out)
                metrics["http"] = dict(w.metrics)
        elif a.iceberg is not None:
            from sharded import Sharded

            metrics = run(
                Sharded(a.pin.parent / "pages", a.iceberg), pin, a.sql, opts, out
            )
        else:
            metrics = run(
                Local(a.pin.parent / "objects", a.data), pin, a.sql, opts, out
            )
        if a.plan_only:
            http = metrics.get("http", {})
            check(
                not http.get("data_gets", 0)
                and not http.get("data_bytes", 0)
                and not out.tell()
                and "answer" not in metrics
                and "sql" not in metrics,
                "unexpected execution in metadata-only mode",
            )
            print(
                json.dumps(
                    dict(
                        mode="plan",
                        files=metrics["files"],
                        row_groups=metrics["groups"],
                        index_gets=http.get("index_gets", metrics["index_gets"]),
                        index_bytes=http.get("index_bytes", metrics["index_bytes"]),
                        planned_data_gets=metrics["planned_gets"],
                        planned_data_bytes=metrics["planned_bytes"],
                        fetched_data_gets=0,
                        fetched_data_bytes=0,
                    )
                )
            )
        if a.stats or (opts.engine == "plan" and not a.plan_only):
            print(json.dumps(metrics), file=sys.stderr)
        out.seek(0)
        shutil.copyfileobj(out, sys.stdout.buffer, length=65536)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError, KeyError) as error:
        print("Remote query failed.", error, file=sys.stderr)
        sys.exit(2)
