"""Run local scatter/gather over a prepared ZDR1 disk snapshot."""

import argparse
import json
import sys
from pathlib import Path

from coordinator import Options, Pool, run
from native import Zero
from r2_pages import Local, check, read_ticket


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--bin", type=Path, required=True)
    p.add_argument("--pin", type=Path, required=True)
    p.add_argument("-q", "--sql", required=True)
    p.add_argument("--stats", action="store_true")
    p.add_argument("--scan", action="store_true")
    for name, default in vars(Pool()).items():
        p.add_argument("--" + name.replace("_", "-"), type=int, default=default)
    bounds = [
        "groups",
        "scratch_mib",
        "data_mib",
        "reads",
        "index_mib",
        "index_gets",
        "result_mib",
        "stage_mib",
    ]
    for name in bounds:
        p.add_argument("--" + name.replace("_", "-"), type=int, default=getattr(Options(), name))
    a = p.parse_args()
    root = a.pin.parent
    pool = Pool(**{name: getattr(a, name) for name in vars(Pool())})
    opts = Options(scan=a.scan, **{name: getattr(a, name) for name in bounds})
    ticket = read_ticket(a.pin)
    check(
        ticket["mode"] == "disk" and (root / "objects").is_dir(), "expected a prepared local snapshot"
    )
    store = Local(root / "objects", root / "data" if (root / "data").is_dir() else None)
    metrics = run(Zero(a.bin), store, ticket, a.sql, opts, pool, sys.stdout.buffer)
    sys.stdout.buffer.flush()
    if a.stats:
        metrics["answer"].pop("preview")
        print(json.dumps(metrics, allow_nan=False), file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError, KeyError, IndexError, TypeError, AssertionError) as exc:
        print("Scatter/gather failed.", exc, file=sys.stderr)
        sys.exit(2)
