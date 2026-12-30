"""Small public synthetic controls only. Never change the existing R2 study."""

import argparse
import secrets
from pathlib import Path

import distinct
import fixtures
from fleet import WORK, disk
from r2_pages import Directory, Local, check, read_ticket
from r2_stream_store import binding


class Mirror:
    def __init__(self, w, folder):
        self.w = w
        self.local = Local(folder)
        self.mode = w.mode
        self.run = w.w.run
        self.data = folder

    def put(self, raw, kind="index"):
        obj = self.w.put(raw, kind)
        check(self.w.span(obj, 0, len(raw), kind) == raw, "upload readback")
        if kind == "data":
            self.local.put(raw, "data")
        return obj


def make(parent):
    parent.mkdir(parents=True)
    disk()
    run = secrets.token_hex(8)
    (parent / "run").write_text(run)
    with binding(run, publish=True) as wire:
        check(wire.mode == "R2", "wrong store")
        # One changed file. All other objects are shared across two pins.
        for version, folder in enumerate(("first", "second"), 1):
            path = parent / folder
            fixtures.snapshot(path, version, sink=Mirror(wire, parent / "originals"))
            d = Directory(wire, read_ticket(path / "pin"))
            check(d.count == 12 and d.meta["identity"]["sequence"] == version, "wrong fixture")
        # Keep a million result keys but use 16 actual Parquet files, so
        # remote upload/download costs can be seen separately from churn.
        path = parent / "many"
        path.mkdir()
        distinct.build(wire, path, 16, width=65536)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=WORK / "samples")
    make(p.parse_args().out)
