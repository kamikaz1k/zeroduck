"""Run an indexed query against a configured read-only worker pool."""

import argparse
import json
import os
import sys
from contextlib import ExitStack
from pathlib import Path

from attached import Attached
from endpoints import Indexed, PoolClient
from fleet import WORK
from query_job import definition, execute_query
from r2_pages import check, encode, integer, read_ticket
from sizing import Profile, Sizer


def parser():
    p = argparse.ArgumentParser(prog="./zeroduck", description=__doc__, allow_abbrev=False)
    p.add_argument("--worker-pool", required=True, type=Path, metavar="CONFIG")
    p.add_argument("--pin", "--r2-pin", type=Path)
    p.add_argument("-q", "--sql")
    p.add_argument(
        "--native-dir",
        type=Path,
        help="Run the verified planner and gatherer directly on Linux ARM64",
    )
    p.add_argument("--readers", help="auto or 1..16, bounded by the configured pool")
    p.add_argument("--stats", action="store_true")
    p.add_argument("--deadline-ms", type=int, help="Advisory end-to-end latency target")
    p.add_argument("--queue-ms", type=int, help="Time already spent waiting before dispatch")
    p.add_argument(
        "--worker-budget-ms", type=int, help="Reserve a total of this many attempt milliseconds"
    )
    p.add_argument(
        "--max-calls", type=int, help="Bound successful and lost worker invocations together"
    )
    p.add_argument(
        "--max-inflight-mib", type=int, help="Cap the sum of simultaneously assigned range bytes"
    )
    for key in (
        "batch-files",
        "attempts",
        "groups-in-memory",
        "data-mib",
        "reads",
        "index-mib",
        "index-gets",
        "index-window",
        "result-mib",
    ):
        p.add_argument("--" + key, type=int)
    disk = p.add_mutually_exclusive_group()
    disk.add_argument(
        "--checkpoint-dir", type=Path, help="Optional attached disk with fixed readers"
    )
    disk.add_argument("--resume", type=Path, metavar="CHECKPOINT")
    return p


def config(path):
    with path.open("rb") as f:
        raw = f.read(65537)
    check(len(raw) <= 65536, "pool configuration too large")
    cfg = json.loads(raw)
    for row in [cfg, *cfg["workers"]]:
        for key in ("key_file", "ca_file", "token_file", "lease_file"):
            if key in row:
                row[key] = str(path.parent / row[key])
    return cfg


def specified(opts, name, default):
    val = getattr(opts, name)
    return default if val is None else val


def prepare(args, cfg, width):
    params = ("data_mib", "reads", "index_mib", "index_gets", "index_window", "result_mib")
    limits = ("deadline_ms", "queue_ms", "max_inflight_mib", "max_calls", "worker_budget_ms")
    schedule = {k: getattr(args, k) for k in limits if getattr(args, k) is not None}
    if args.resume:
        immutable = (
            "readers",
            "pin",
            "sql",
            "batch_files",
            "attempts",
            "groups_in_memory",
            *params,
        )
        check(
            not schedule and all(getattr(args, k) is None for k in immutable),
            "resume uses its original pin and settings",
        )
        return None, None
    check(args.pin and args.sql, "provide --pin and --sql")
    pin = read_ticket(args.pin)
    check(
        pin["mode"] == cfg["origin"]["mode"] and pin["format"] == "ZDR1", "expected a matching pin"
    )
    explicit = args.readers
    if args.checkpoint_dir:
        check(
            not schedule and explicit != "auto",
            "disk recovery requires fixed readers and its own persisted budgets",
        )
        readers = integer(int(explicit) if explicit is not None else min(width, 2), 1, width)
        sizing = None
    else:
        fixed = (
            None
            if explicit == "auto"
            else (min(width, 4) if explicit is None else integer(int(explicit), 1, width))
        )
        readers = fixed or width
        sizing = Sizer(Profile(**cfg.get("profile", {})), fixed=fixed, **schedule)
    spec = definition(
        pin,
        args.sql,
        readers=readers,
        batch=specified(args, "batch_files", 4),
        attempts=specified(args, "attempts", 3),
        groups=specified(args, "groups_in_memory", 8192),
        index_window=specified(args, "index_window", 4),
        codec="zlib1",
    )
    spec["options"].update({k: getattr(args, k) for k in params if getattr(args, k) is not None})
    return spec, sizing


def main(args):
    cfg = config(args.worker_pool)
    fleet = PoolClient(cfg)
    spec, sizing = prepare(args, cfg, fleet.width)
    with ExitStack() as stack:
        disk = resume = None
        if args.resume:
            disk = stack.enter_context(Attached(args.resume, resume=True))
            run, resume = disk.identity()
        else:
            run = spec["pin"]["run"]
        store = Indexed(cfg, run)
        if args.checkpoint_dir:
            disk = stack.enter_context(Attached(args.checkpoint_dir))
        scratch = WORK if args.native_dir is None else Path(os.environ.get("TMPDIR", "/tmp"))
        if args.native_dir is None:
            WORK.mkdir(exist_ok=True, parents=True)
        row = execute_query(
            store,
            fleet,
            spec=spec,
            checkpoint=disk,
            resume=resume,
            sizing=sizing,
            native_dir=args.native_dir,
            scratch=scratch,
            output=sys.stdout.buffer,
        )
        sys.stdout.buffer.flush()
        if args.stats:
            row["answer"].pop("preview")
            row["rpc"] = fleet.summary()
            row["storage_mode"] = store.mode
            row["known_network_bytes"] = (
                sum(r["rx"] for r in row["traffic"].values())
                + row["rpc"].get("request_bytes", 0)
                + row["rpc"].get("response_bytes", 0)
            )
            sys.stderr.buffer.write(encode(row) + b"\n")


if __name__ == "__main__":
    try:
        main(parser().parse_args())
    except ModuleNotFoundError:
        sys.exit("Missing a worker-pool dependency. See benchmarks/platforms/README.md.")
    except Exception as exc:  # noqa: BLE001 - provider errors can include signed URLs
        # Never include a provider exception, signed URL or local key in a diagnostic.
        message = (
            str(exc)
            if type(exc) is ValueError and str(exc).replace(" ", "").isalpha()
            else type(exc).__name__
        )
        sys.exit("ZeroDuck worker-pool query failed (" + message + ").")
