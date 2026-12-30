"""Benchmark isolated readers using only pinned R2 GETs. Never publish results to R2."""

import argparse
import json
from contextlib import nullcontext
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryDirectory

from attached import Attached
from campaign import setup
from fleet import WORK, Fleet, disk, staged
from metrics import READ_BLOCKS, by_read, read_grid, traffic
from objects import Store, binding
from query_job import definition, execute_query
from r2_pages import check, write_ticket


def refresh(out):
    import live

    s = live.status()
    rows = [json.loads(p.read_bytes()) for p in sorted(out.glob("read-*.json"))]
    e = s["exchange"]
    e.update(reads=by_read(rows), read_count=len(rows))
    # A new study has its own totals. Do not pair it with old traffic.
    for key in ("indexed", "read_footprint"):
        e.pop(key, None)
    s["at"] = live.now()
    live.write(live.STATE, s)


def run(args):
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    pin, ref, queries = setup(args.block, WORK / "samples")
    model = args.block == "model"
    with binding(pin["run"], ranges_only=True) as ep, staged() as app:
        for w, group in groupby(read_grid(args.block), key=lambda x: x[1]):
            pending = []
            for name, _, tag, rep, mode, codec in group:
                check(tag in ("zi", "di"), "live trials require indexed selection")
                path = out / f"read-{name}-{w}-{tag}-{rep}-{mode}-{codec}.json"
                if path.exists():
                    check(args.continue_run, "previous run present")
                    continue
                pending.append((name, tag, rep, mode, codec, path))
            if not pending:
                continue
            with Fleet(app, w) as fleet:
                for name, tag, rep, mode, codec, path in pending:
                    case = queries[name]
                    refcase = ref["cases"][name]
                    check(case.sql == refcase["sql"], "different SQL")
                    free = disk()
                    print(
                        "start",
                        name,
                        w,
                        tag,
                        rep,
                        mode,
                        codec,
                        round(free / 2**30, 1),
                        "GiB free",
                        flush=True,
                    )
                    spec = definition(
                        pin,
                        case.sql,
                        readers=w,
                        batch=4 if model else 2,
                        groups=4096,
                        index_window=6 if model else 1,
                        scan=False,
                        case=case if tag[0] == "d" else None,
                        codec=codec,
                    )
                    store = Store(ep, pin["run"])
                    with (
                        TemporaryDirectory(dir=WORK, prefix="checkpoints-") as tmp,
                        Attached(Path(tmp) / "job") if mode == "disk" else nullcontext() as log,
                    ):
                        r = execute_query(store, fleet, spec=spec, checkpoint=log)
                    check(
                        r["answer"] == refcase["answer"] and r["inventory"] == ref["files"],
                        "reference mismatch",
                    )
                    check(r["handoff"] == mode and set(r["traffic"]) <= {"data", "index"}, "wrong read path")
                    net = traffic(r)
                    check(
                        net["puts"] == 0 and net["total"] == r["data_bytes"] + r["index_bytes"],
                        "extra R2 traffic",
                    )
                    check(
                        r["retries"] == net["retries"] == 0 and r["launched"] == r["tasks"],
                        "unexpected retry",
                    )
                    r.update(
                        case=name,
                        tag=tag,
                        rep=rep,
                        codec=codec,
                        boot_ns=fleet.launches.copy(),
                        disk_gib=[round(v / 2**30, 2) for v in (free, disk())],
                    )
                    write_ticket(path, r)
                    print(
                        "match",
                        round(r["ns"] / 1e9, 3),
                        "s",
                        net["gets"],
                        "GET, 0 PUT",
                        net["total"],
                        "bytes",
                        r["pipe_body_bytes"],
                        "pipe",
                        sum(k.get("write", 0) for k in r["local_io"].values()),
                        "local",
                        flush=True,
                    )
                    if args.dashboard:
                        refresh(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("block", nargs="?", default="quick", choices=READ_BLOCKS)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--dashboard", action="store_true")
    p.add_argument("--continue-run", action="store_true")
    run(p.parse_args())
