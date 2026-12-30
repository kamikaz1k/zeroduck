"""Compare warm ARM64 guests end-to-end, through a real private R2 binding."""

import argparse
import json
from itertools import groupby
from pathlib import Path

from cases import CASES, Case
from fleet import WORK, Fleet, disk, staged
from metrics import (
    ROOT,
    by_encoding,
    by_window,
    encoding_grid,
    grid,
    summarize,
    traffic,
    window_grid,
)
from objects import Store, binding
from query_job import definition
from query_job import execute_logged as execute_query
from r2_pages import check, read_ticket, write_ticket


def setup(block, samples):
    remote = ROOT / ".build/remote-stream"
    pin, oracle, queries = (remote / "r2" / "pin", remote / "reference.json", CASES)
    if block in ("many", "pack"):
        pin, oracle = samples / "many" / "pin", samples / "many" / "reference.json"
        queries = {"distinct": CASES["full-output"]}
    if block in ("model", "pages"):
        pin, oracle = remote / "capacity-r2" / "pin", remote / "capacity-r2" / "reference.json"
        queries = {"near64": Case(2, True), "far64": Case(-3, True)}
    ref = json.loads(oracle.read_bytes())
    check(ref["duckdb"] == "2.0.1", "reference changed")
    return read_ticket(pin), ref, queries


def refresh(out):
    import live

    s = live.status()
    rows = [json.loads(p.read_bytes()) for p in sorted(out.glob("trial-*.json"))]
    s["exchange"]["trials"] = summarize(rows)
    s["exchange"]["completed"] = len(rows)
    extra = [json.loads(p.read_bytes()) for p in sorted(out.glob("encoding-*.json"))]
    if extra:
        s["exchange"]["encoding"] = by_encoding(extra)
        s["exchange"]["encoded_trials"] = len(extra)
    windows = [json.loads(p.read_bytes()) for p in sorted(out.glob("pages-*.json"))]
    if windows:
        s["exchange"]["pages"] = by_window(windows)
        s["exchange"]["page_trials"] = len(windows)
    s["at"] = live.now()
    live.write(live.STATE, s)


def run(args):
    pin, ref, queries = setup(args.block, args.samples)
    out = args.out
    out.mkdir(exist_ok=True, parents=True)
    with binding(pin["run"], ranges_only=False) as ep, staged() as app:
        order = (
            window_grid()
            if args.block == "pages"
            else encoding_grid(args.block)
            if args.block in ("pack", "small")
            else grid(args.block)
        )
        for w, part in groupby(order, key=lambda x: x[1]):
            pending = []
            for name, _, tag, rep, *enc in part:
                window = enc[0] if args.block == "pages" else 1
                codec = enc[0] if args.block in ("pack", "small") else "raw"
                area = (
                    f"pages-{window}" if args.block == "pages" else ("encoding-" + codec) if enc else "trial"
                )
                dst = out / f"{area}-{name}-{w}-{tag}-{rep}.json"
                if dst.exists():
                    check(args.continue_run, "trial already exists")
                    continue
                pending.append((name, tag, rep, dst, codec, window))
            if not pending:
                continue
            disk()
            with Fleet(app, w) as fleet:
                for name, tag, rep, dst, codec, window in pending:
                    case = queries[name]
                    reference = ref["cases"][name]
                    check(reference["sql"] == case.sql, "wrong original SQL")
                    free = disk()
                    print(
                        "start",
                        name,
                        w,
                        tag,
                        rep,
                        codec,
                        "window",
                        window,
                        round(free / 2**30, 1),
                        "GiB free",
                        flush=True,
                    )
                    spec = definition(
                        pin,
                        case.sql,
                        readers=w,
                        batch=4 if args.block in ("model", "pages") else 2,
                        index_window=window,
                        groups=4096,
                        scan=tag[1] == "s",
                        case=case if tag[0] == "d" else None,
                        codec=codec,
                    )
                    store = Store(ep, pin["run"], ranges_only=False)
                    row = execute_query(store, fleet, spec=spec)
                    check(row["answer"] == reference["answer"], "answer differs from independent scan")
                    check(row["inventory"] == ref["files"], "wrong inventory")
                    row.update(
                        case=name,
                        tag=tag,
                        rep=rep,
                        boot_ns=fleet.launches.copy(),
                        disk_gib=[round(v / (1 << 30), 2) for v in (free, disk())],
                    )
                    if args.block in ("pack", "small"):
                        row.update(codec=codec)
                    write_ticket(dst, row)
                    tr = traffic(row)
                    print(
                        "matched",
                        name,
                        w,
                        tag,
                        rep,
                        round(row["ns"] / 1e9, 3),
                        "seconds",
                        tr["total"],
                        "bytes",
                        tr["ratio"],
                        "x",
                        flush=True,
                    )
                    if args.dashboard:
                        refresh(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("block", choices=("census", "scan", "many", "model", "pack", "small", "pages"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--samples", type=Path, default=WORK / "samples")
    p.add_argument("--continue-run", action="store_true")
    p.add_argument("--dashboard", action="store_true")
    run(p.parse_args())
