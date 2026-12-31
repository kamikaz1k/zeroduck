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
    p = argparse.ArgumentParser(
        prog="./zeroduck", description=__doc__, allow_abbrev=False
    )
    p.add_argument("--worker-pool", required=True, type=Path, metavar="CONFIG")
    p.add_argument("--pin", "--r2-pin", type=Path)
    p.add_argument(
        "--right-pin",
        type=Path,
        help="Explicit immutable input u for distributed JOIN u",
    )
    p.add_argument("-q", "--sql")
    p.add_argument(
        "--native-dir",
        type=Path,
        help="Run the verified planner and gatherer directly on Linux ARM64",
    )
    p.add_argument("--readers", help="auto or 1..16, bounded by the configured pool")
    p.add_argument(
        "--reducers",
        type=int,
        choices=(1, 2, 4),
        default=1,
        help="Opt into peer GROUP BY on four dedicated Linux TLS slots (default 1 on coordinator)",
    )
    p.add_argument("--stats", action="store_true")
    p.add_argument(
        "--peer-membership",
        type=Path,
        help="Operator's atomic ready list for a dedicated peer query",
    )
    p.add_argument(
        "--peer-status", type=Path, help="Private local status and safe-to-stop acknowledgements"
    )
    p.add_argument(
        "--peer-link-mib-s", type=int, help="Pace all data reads in this query (one wave can burst)"
    )
    p.add_argument(
        "--retry-reader",
        action="store_true",
        help="Keep up to 8 MiB of task descriptions for one confirmed reader loss at a wave boundary",
    )
    p.add_argument(
        "--auto-batch",
        action="store_true",
        help="Pack indexed files by projected bytes and range GETs (up to eight files)",
    )
    p.add_argument("--batch-mib", type=int, help="Target MiB with --auto-batch (default 8)")
    p.add_argument("--batch-gets", type=int, help="Target GETs with --auto-batch (default 8)")
    p.add_argument(
        "--peer-disk-mib",
        type=int,
        help="Temporary local disk per dedicated SQL process (192..3072 MiB, deployment opt-in required)",
    )
    p.add_argument(
        "--peer-replay",
        action="store_true",
        help="On definite state loss, allow one replay of the original pins under the same budgets",
    )
    p.add_argument(
        "--stage-tasks", type=int, help="Tasks per peer round, 1 to 1024 (default 256)"
    )
    p.add_argument(
        "--peer-timeout-s",
        type=int,
        help="Whole peer query time budget, 1 to 86400 seconds (default 180)",
    )
    p.add_argument(
        "--distributed-sql",
        action="store_true",
        help="Use signed-key DISTINCT, ORDER BY, ordered matches or ranked join counts on two or four reducers",
    )
    p.add_argument("--deadline-ms", type=int, help="Advisory end-to-end latency target")
    p.add_argument(
        "--queue-ms", type=int, help="Time already spent waiting before dispatch"
    )
    p.add_argument(
        "--worker-budget-ms",
        type=int,
        help="Reserve a total of this many attempt milliseconds",
    )
    p.add_argument(
        "--max-calls",
        type=int,
        help="Bound successful and lost worker invocations together",
    )
    p.add_argument(
        "--max-inflight-mib",
        type=int,
        help="Cap the sum of simultaneously assigned range bytes",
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
    p.add_argument(
        "--restart-limit",
        type=int,
        choices=(1, 2, 3),
        help="Opt in to Linux coordinator restarts after SIGKILL with a new --checkpoint-dir",
    )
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
    changing = args.peer_membership is not None
    peer = args.reducers > 1 or changing
    if args.retry_reader:
        check(
            changing
            and args.distributed_sql
            and args.reducers < 4
            and args.peer_disk_mib is not None,
            "reader retry needs a ready list and pinned disk reducers",
        )
    check(
        args.auto_batch or (args.batch_mib is None and args.batch_gets is None),
        "batch targets require --auto-batch",
    )
    if args.auto_batch:
        check(not args.resume and not args.checkpoint_dir, "packing requires direct reads")
    check(changing == bool(args.peer_status), "supply both membership and status paths")
    check(args.peer_link_mib_s is None or changing, "link sample requires membership")
    if changing:
        check(not args.peer_replay, "full replay requires a fixed fleet")
        if args.peer_link_mib_s is not None:
            integer(args.peer_link_mib_s, 1, 1_000_000)
    if getattr(args, "restart_limit", None) is not None:
        check(
            args.checkpoint_dir and args.native_dir and sys.platform == "linux",
            "automatic restart needs native Linux and a new checkpoint",
        )
    params = (
        "data_mib",
        "reads",
        "index_mib",
        "index_gets",
        "index_window",
        "result_mib",
    )
    limits = (
        "deadline_ms",
        "queue_ms",
        "max_inflight_mib",
        "max_calls",
        "worker_budget_ms",
    )
    schedule = {k: getattr(args, k) for k in limits if getattr(args, k) is not None}
    check(
        not args.right_pin or args.distributed_sql, "right pin requires distributed SQL"
    )
    if (
        args.stage_tasks is not None
        or args.peer_timeout_s is not None
        or args.peer_replay
    ):
        check(peer, "staging requires peer reducers")
    if args.peer_disk_mib is not None:
        check(args.distributed_sql, "disk requires distributed sql")
    if args.distributed_sql:
        check(
            peer,
            "distributed SQL requires two or four peer reducers or a ready list",
        )
    if peer:
        check(
            args.native_dir
            and width == 4
            and args.readers in (None, "4")
            and not (schedule or args.checkpoint_dir or args.resume)
            and cfg.get("dedicated_peers") is True,
            "peer merge requires four dedicated native slots and direct reads",
        )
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
        pin["mode"] == cfg["origin"]["mode"] and pin["format"] == "ZDR1",
        "expected a matching pin",
    )
    explicit = args.readers
    if args.checkpoint_dir:
        check(
            not schedule and explicit != "auto",
            "disk recovery requires fixed readers and its own persisted budgets",
        )
        readers = integer(
            int(explicit) if explicit is not None else min(width, 2), 1, width
        )
        sizing = None
    else:
        fixed = (
            None
            if explicit == "auto"
            else (
                min(width, 4) if explicit is None else integer(int(explicit), 1, width)
            )
        )
        readers = fixed or width
        sizing = None if peer else Sizer(Profile(**cfg.get("profile", {})), fixed=fixed, **schedule)
    spec = definition(
        pin,
        args.sql,
        readers=readers,
        batch=specified(args, "batch_files", 8 if args.auto_batch else 4),
        attempts=specified(args, "attempts", 3),
        groups=specified(args, "groups_in_memory", 8192),
        index_window=specified(args, "index_window", 4),
        codec="zlib1",
    )
    spec["options"].update(
        {k: getattr(args, k) for k in params if getattr(args, k) is not None}
    )
    if args.auto_batch:
        spec["packing"] = dict(
            mib=integer(specified(args, "batch_mib", 8), 1, 512),
            gets=integer(specified(args, "batch_gets", 8), 1, 512),
        )
    if args.right_pin:
        spec["right_pin"] = read_ticket(args.right_pin)
    if args.peer_replay:
        check(spec["pool"]["attempts"] > 1, "no replay attempts")
        spec["peer_replay"] = True
    if args.peer_disk_mib is not None:
        from peer_spill import configuration

        spec["peer_disk_mib"] = configuration(args.peer_disk_mib)["mib"]
    if args.retry_reader:
        spec["retry_reader"] = True
    if args.stage_tasks is not None:
        spec["stage_tasks"] = integer(args.stage_tasks, 1, 1024)
    if args.peer_timeout_s is not None:
        spec["peer_timeout_s"] = integer(args.peer_timeout_s, 1, 86400)
    return spec, sizing


def report(row, storage_mode):
    row["answer"].pop("preview", None)
    row["storage_mode"] = storage_mode
    row["known_network_bytes"] = (
        sum(r["rx"] for r in row["traffic"].values())
        + row["rpc"].get("request_bytes", 0)
        + row["rpc"].get("response_bytes", 0)
        + row.get("exchange", {}).get("peer_bytes", 0)
        + row.get("exchange", {}).get("peer_requests", 0)
    )
    if "replay" in row:
        r = row["replay"]
        seen = row["exchange"]["peer_requests"] + row["exchange"]["peer_bytes"]
        row["known_network_bytes"] += r["peer_seen"] - seen
        row["peer_transfer_allowance_used"] = r["peer_high"]
        row["reserved_storage_bytes"] = r["used"].get("index_bytes", 0) + r["used"].get(
            "data_bytes", 0
        )
        row["reserved_storage_gets"] = r["used"].get("index_gets", 0) + r["used"].get(
            "data_gets", 0
        )
    if "index_charged" in row:
        # Traffic and RPC counters cover this process. An earlier owner
        # may have died before receiving any usage counters from workers.
        row["reserved_storage_bytes"] = (
            row["charged_bytes"] + row["index_charged"]["bytes"]
        )
        row["reserved_storage_gets"] = (
            row["charged_gets"] + row["index_charged"]["gets"]
        )
    sys.stderr.buffer.write(encode(row) + b"\n")


def main(args):
    cfg = config(args.worker_pool)
    fleet = PoolClient(cfg)
    spec, sizing = prepare(args, cfg, fleet.width)
    if args.peer_membership:
        from membership import FileControl

        fleet.membership = FileControl(args.peer_membership, args.peer_status, args.peer_link_mib_s)
    if args.restart_limit is not None:
        from supervise import supervise

        result = supervise(
            cfg,
            spec,
            args.checkpoint_dir,
            args.native_dir,
            Path(os.environ.get("TMPDIR", "/tmp")),
            args.restart_limit,
            sys.stdout.buffer,
        )
        sys.stdout.buffer.flush()
        if args.stats:
            report(result, result["storage_mode"])
        return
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
        scratch = (
            WORK if args.native_dir is None else Path(os.environ.get("TMPDIR", "/tmp"))
        )
        if args.native_dir is None:
            WORK.mkdir(exist_ok=True, parents=True)
        if args.reducers > 1 or args.peer_membership:
            from query_job import Installed
            from peer_query import run

            row = run(
                store,
                fleet,
                spec,
                Installed(args.native_dir),
                scratch,
                args.reducers,
                relation=args.distributed_sql,
                output=sys.stdout.buffer,
            )
        else:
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
            row["rpc"] = fleet.summary()
            report(row, store.mode)


if __name__ == "__main__":
    try:
        main(parser().parse_args())
    except ModuleNotFoundError:
        sys.exit(
            "Missing a worker-pool dependency. See benchmarks/platforms/README.md."
        )
    except Exception as exc:  # noqa: BLE001 - provider errors can include signed URLs
        # Never include a provider exception, signed URL or local key in a diagnostic.
        message = (
            str(exc)
            if type(exc) is ValueError and str(exc).replace(" ", "").isalpha()
            else type(exc).__name__
        )
        sys.exit("ZeroDuck worker-pool query failed (" + message + ").")
