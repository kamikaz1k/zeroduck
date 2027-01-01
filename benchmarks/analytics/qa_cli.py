"""Opt-in analytical SQL with a ZQA1 pin. Linux ARM64."""

from __future__ import annotations

import argparse
import platform
import sys
from pathlib import Path

from qa_driver import Budget, run
from qa_native import FinalOutput
from r2_pages import Local, check, encode, read_ticket


def parser():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--pin", type=Path, required=True, help="trusted ZQA1 ticket")
    p.add_argument(
        "--lookup-pin", type=Path, help="second local ZQA1 pin for an inner join"
    )
    p.add_argument(
        "--lookup-mib", type=int, help="require one build of 1–64 MiB (default splits at 64 MiB)"
    )
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--objects", type=Path, help="directory of immutable local objects"
    )
    group.add_argument(
        "--worker-pool", type=Path, help="private HTTPS worker configuration"
    )
    p.add_argument("--native-dir", type=Path, default=Path(".build/vm-input/analytics"))
    p.add_argument("-q", "--sql", required=True)
    p.add_argument("--scratch-dir", type=Path)
    p.add_argument(
        "--no-index", action="store_true", help="bypass pruning, still recheck all rows"
    )
    p.add_argument(
        "--stats", action="store_true", help="send the resource receipt to stderr"
    )
    for option in Budget.__dataclass_fields__:
        p.add_argument(
            "--" + option.replace("_", "-"), type=int, default=getattr(Budget, option)
        )
    return p


def main(args):
    check(
        platform.system() == "Linux" and platform.machine() == "aarch64",
        "analytical queries require the Linux ARM64 coordinator",
    )
    pin = read_ticket(args.pin)
    budget = Budget(**{k: getattr(args, k) for k in Budget.__dataclass_fields__})
    check(
        args.lookup_mib is None or args.lookup_pin, "--lookup-mib requires --lookup-pin"
    )
    check(not (args.lookup_pin and args.worker_pool), "joins require local --objects")
    if args.worker_pool:
        from endpoints import Indexed, PoolClient
        from pool_cli import config

        cfg = config(args.worker_pool)
        check(
            all("url" in w and w["url"].endswith("/task") for w in cfg["workers"]),
            "use dedicated worker endpoints for analytical SQL",
        )
        store = Indexed(cfg, pin["run"])
        channels = PoolClient(cfg).channels
    else:
        check(args.objects.is_dir(), "missing local object directory")
        store = Local(args.objects)
        channels = None
    with FinalOutput(args.scratch_dir) as result:
        options = {"no_index": args.no_index, "folder": args.scratch_dir, "result": result}
        if args.lookup_pin:
            from qa_join import join

            _, stats = join(
                args.native_dir,
                store,
                pin,
                read_ticket(args.lookup_pin),
                args.sql,
                budget,
                lookup_mib=args.lookup_mib,
                **options,
            )
        else:
            _, stats = run(
                args.native_dir,
                store,
                pin,
                args.sql,
                budget,
                channels=channels,
                **options,
            )
        result.write_to(sys.stdout.buffer)
    if args.stats:
        sys.stderr.buffer.write(encode(stats) + b"\n")


if __name__ == "__main__":
    try:
        main(parser().parse_args())
    except (ValueError, TimeoutError) as exc:
        print(f"ZeroDuck analytical query failed ({exc})", file=sys.stderr)
        raise SystemExit(2) from None
    except Exception:  # noqa: BLE001 - never echo grants from a transport exception
        # Never echo remote grants or configuration on transport errors.
        print(
            "ZeroDuck analytical query failed. Check the pin, worker and storage setup.",
            file=sys.stderr,
        )
        raise SystemExit(2) from None
