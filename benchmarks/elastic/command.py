"""Read-only R2 scatter/gather with optional coordinator checkpoints."""

import argparse
import json
import os
import subprocess
import sys
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path

from attached import Attached
from fleet import WORK, Fleet, disk, staged
from metrics import traffic
from objects import Store, binding
from query import Options
from query_job import definition, execute_query
from r2_pages import check, hexword, integer, read_ticket, write_ticket
from scatter_limits import Pool

DEFAULTS = Options(scratch_mib=48, stage_mib=4096, data_mib=4096, result_mib=64, index_window=1)
LIMITS = (
    "groups",
    "scratch_mib",
    "stage_mib",
    "data_mib",
    "reads",
    "index_gets",
    "index_mib",
    "index_window",
    "result_mib",
)
WORKERS = Pool(batch_files=2, attempts=3, partial_mib=8)


def parser():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--direct", action="store_true")
    mode.add_argument("--checkpoint-dir", type=Path)
    mode.add_argument("--job", type=Path)
    mode.add_argument("--resume", type=Path)
    p.add_argument("--r2-checkpoints", action="store_true")
    p.add_argument("--pin", type=Path)
    p.add_argument("--sql")
    p.add_argument("--scan", action="store_true")
    p.add_argument("--compress-partials", action="store_true")
    p.add_argument("--stats", action="store_true")
    for name in LIMITS + tuple(vars(WORKERS)):
        p.add_argument("--" + name.replace("_", "-"), type=int)
    return p


def parameters(a, local=None):
    names = LIMITS + tuple(vars(WORKERS))
    check(not a.job or a.r2_checkpoints, "remote jobs require explicit --r2-checkpoints")
    check(not a.r2_checkpoints or a.job or a.resume, "unexpected remote checkpoint flag")
    if a.resume:
        check(
            not a.pin
            and not a.sql
            and not a.scan
            and not a.compress_partials
            and all(getattr(a, k) is None for k in names),
            "resume uses saved settings",
        )
        if not a.r2_checkpoints:
            check(local is not None, "expected a locked local checkpoint directory")
            run, job = local.identity()
            return run, job, None
        h = read_ticket(a.resume)
        check(set(h) == {"format", "run", "id"} and h["format"] == "ZDE1", "invalid recovery handle")
        return hexword(h["run"], 16), hexword(h["id"]), None
    check(a.pin and a.sql, "a query requires a pin and SQL")
    path = a.checkpoint_dir or a.job
    if path:
        check(
            path.parent.is_dir() and not os.path.lexists(path),
            "use a fresh checkpoint path in an existing directory",
        )
    pin = read_ticket(a.pin)
    check(pin["mode"] == "R2" and pin["format"] == "ZDR1", "expected an R2 pin")

    def settings(name, base):
        x = getattr(a, name)
        return getattr(base, name) if x is None else x

    pool = Pool(**{k: settings(k, WORKERS) for k in vars(WORKERS)})
    opts = Options(scan=a.scan, **{k: settings(k, DEFAULTS) for k in LIMITS})
    integer(pool.readers, 1, 4)
    integer(pool.partial_mib, 1, 8)
    integer(opts.scratch_mib, 0, 48)
    integer(opts.result_mib, 1, 64)
    integer(opts.index_window, 1, 6)
    spec = definition(pin, a.sql, codec="zlib1" if a.compress_partials else "raw")
    spec.update(pool=asdict(pool), options=asdict(opts))
    return hexword(pin["run"], 16), None, spec


def main():
    a = parser().parse_args()
    with ExitStack() as stack:
        local = None
        if a.resume and not a.r2_checkpoints:
            local = stack.enter_context(Attached(a.resume, resume=True))
        run, resume, spec = parameters(a, local)
        check(os.environ.get("ZERODUCK_R2_BUCKET"), "set ZERODUCK_R2_BUCKET to the private study bucket")
        WORK.mkdir(exist_ok=True, parents=True)
        disk()
        ep = stack.enter_context(binding(run, ranges_only=not a.r2_checkpoints))
        app = stack.enter_context(staged(controls=False))
        store = Store(ep, run, ranges_only=not a.r2_checkpoints)
        if a.checkpoint_dir:
            local = stack.enter_context(Attached(a.checkpoint_dir))

        def hook(stage, journal, *_):
            if stage == "started" and a.job:
                write_ticket(a.job, {"format": "ZDE1", "run": run, "id": journal.job})

        # The saved profile is validated by execute_query before takeover.
        # No comparison binary is present in a CLI bundle.
        with Fleet(app, 4, lazy=True) as fleet:
            row = execute_query(
                store,
                fleet,
                spec=spec,
                resume=resume,
                checkpoint=store if a.r2_checkpoints else local,
                hook=hook,
                output=sys.stdout.buffer,
            )
            sys.stdout.buffer.flush()
            if a.stats:
                row["answer"].pop("preview")
                row.update(network=traffic(row), boot_ns=fleet.launches)
                print(json.dumps(row, allow_nan=False), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        RuntimeError,
        OSError,
        EOFError,
        KeyError,
        IndexError,
        TypeError,
        AssertionError,
        subprocess.SubprocessError,
    ) as exc:
        sys.exit(f"R2 worker query stopped. {exc}")
