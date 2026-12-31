"""Publish the observed Iceberg head into immutable ZDR1 pages and print a pin.

Run the same command after any notification or on a periodic reconciliation.
No event payload is trusted for removals or used as an authoritative snapshot.
"""

import argparse
import json
from contextlib import ExitStack
from pathlib import Path
from time import monotonic_ns

from ice_catalog import OneTable
from ice_guest import guest
from ice_store import connect
from ice_writer import DEFAULT_DISK, DEFAULT_RESERVE, Writer, export
from r2_pages import Blob, check, hexword, read_ticket
from r2_stream_store import Remote
from writer_data import Lake, sha_name


class ObjectLake(Remote):
    """Study layout only. Only new/replaced data needs a version lookup."""

    def __init__(self, wire):
        super().__init__(wire)
        self.run = wire.run

    def admit(self, d):
        h = sha_name(d.path)
        check(
            d.path == self.w.base + self.key(h, "data"),
            "outside this Iceberg namespace",
        )
        return h

    def identify(self, d):
        h = self.admit(d)
        obj = self.w.head(d.path, "changed_data")
        check(obj.sha == h and obj.size == d.size, "unexpected object version")
        return Blob(obj.sha, obj.size, obj.tag)

    def put(self, raw, kind="index"):
        check(kind == "index", "only immutable index page writes are allowed")
        return super().put(raw, kind)

    def sync(self):
        # Each conditional PUT waits for a verified service acknowledgement.
        pass


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    src = arg.add_mutually_exclusive_group(required=True)
    src.add_argument(
        "--lake", type=Path, help="local SqlCatalog with digest-named data/"
    )
    src.add_argument(
        "--publish-r2",
        metavar="RUN",
        help="explicitly publish immutable pages to an existing private R2 study",
    )
    arg.add_argument("--name", default="stream.cells", help="local table identifier")
    arg.add_argument(
        "--out",
        type=Path,
        required=True,
        help="dedicated single-writer checkpoint directory",
    )
    arg.add_argument(
        "--previous",
        type=Path,
        help="abort if the committed checkpoint differs from this pin",
    )
    arg.add_argument(
        "--disk-mib",
        type=int,
        default=DEFAULT_DISK,
        help="limit for each SQLite database",
    )
    arg.add_argument("--reserve-mib", type=int, default=DEFAULT_RESERVE)
    args = arg.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        previous = read_ticket(args.previous) if args.previous else None
        if args.lake:
            from writer_fixture import catalog

            root = args.lake.resolve()
            check((root / "catalog.sqlite").is_file(), "catalog missing")
            cat = catalog(root)
            lake = Lake(args.out / "pages", root / "data")
        else:
            wire, _ = stack.enter_context(connect(hexword(args.publish_r2, 16)))
            lake = ObjectLake(wire)
            check(lake.mode == "R2", "expected R2 binding")
            cat = OneTable(wire)
        builder = stack.enter_context(guest("build"))
        folder = stack.enter_context(guest("post"))
        w = Writer(
            args.out / "state.sqlite",
            lake,
            builder,
            folder,
            disk_mib=args.disk_mib,
            reserve_mib=args.reserve_mib,
        )
        start = monotonic_ns()
        t = cat.load_table(args.name) if args.lake else cat.load_table()
        pin, stats = w.publish(t, previous=previous)
        path = args.out / ("pin-" + pin["identity"]["snapshot"])
        export(path, pin)
        stats["visible_ns"] = monotonic_ns() - start
        if not args.lake:
            stats["storage"] = wire.stats()
            stats["ranges"] = dict(lake.metrics)
        print(json.dumps(dict(pin=str(path), metrics=stats), sort_keys=True))


if __name__ == "__main__":
    main()
