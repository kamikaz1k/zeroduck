"""Rehearse a real 81 -> 45 CELLxGENE replacement. All data and metadata stay local."""

import argparse
import json
import os
from pathlib import Path
from time import monotonic_ns

from common import manifest
from ice_catalog import replace
from ice_guest import guest
from ice_writer import Writer, export
from query import rss
from r2_pages import Directory, check, encode, hexword
from writer_data import Lake
from writer_fixture import SCHEMA, TABLE, catalog, path_for

INITIAL = 3646459829
FINAL = 3603055378
ROWS = 1347714137


def link(root, sha, src):
    path = path_for(root, hexword(sha))
    path.parent.mkdir(exist_ok=True, parents=True)
    if not path.exists():
        os.link(src, path)
    check(os.path.samefile(src, path), "different source fixture")
    return path.as_uri()


def prepare(root):
    root.mkdir(exist_ok=True, parents=True)
    before = [
        link(root, f["sha"], Path(".build/vm-input/census/data") / f["name"])
        for f in manifest()["files"][26:]
    ]
    stage = Path(".build/census/stage-large1")
    after = [
        link(root, h, stage / "closed" / h)
        for h in json.loads((stage / "outputs.json").read_bytes())["order"]
    ]
    check(len(before) == 81 and len(after) == 45, "incomplete CELLxGENE fixtures")
    c = catalog(root)
    check(not c.table_exists(TABLE), "start from a fresh private catalog")
    c.create_namespace("stream")
    t = c.create_table(TABLE, schema=SCHEMA, properties={"format-version": "2"})
    t.add_files(before)
    table = c.load_table(TABLE)
    check(len(table.metadata.snapshots) == 1, "unexpected extra snapshot")
    return table, after


def run(root, out):
    t, paths = prepare(root)
    out.mkdir(parents=True, exist_ok=False)
    lake = Lake(out / "pages", root / "data")
    report = {}

    def progress(stage, c):
        if stage == "inventory" or stage == "ingest":
            print(stage, c["events"], c["opened"], rss(), flush=True)

    with guest("build") as builder, guest("post") as folder:
        w = Writer(out / "state.sqlite", lake, builder, folder, hook=progress)
        for n, size in ((81, INITIAL), (45, FINAL)):
            if n == 45:
                inputs = [task.file for task in t.scan().plan_files()]
                check(len(inputs) == 81, "wrong rewrite inputs")
                replace(t, inputs, paths)
            # Started as soon as the rewrite returns. Excludes the data
            # compaction itself, includes a refresh and pin export.
            start = monotonic_ns()
            t.refresh()
            ticket, c = w.publish(t)
            export(out / f"pin-{n}", ticket)
            c["visible_ns"] = monotonic_ns() - start
            c["sequence"] = pin_seq = ticket["identity"]["sequence"]
            check(pin_seq == (2 if n == 45 else 1), "wrong physical snapshot")
            c["peak_kib"] = rss()
            check(c["peak_kib"] <= 384 * 1024, "writer peak exceeded")
            d = Directory(lake, ticket)
            check(
                c["files"] == c["opened"] == n == d.count
                and c["data_bytes"] == size == d.meta["size"]
                and c.get("retired", 0) == (81 if n == 45 else 0)
                and d.meta["rows"] == ROWS,
                "wrong rewrite",
            )
            c["rows"] = d.meta["rows"]
            report[str(n)] = c
            print(n, c, flush=True)
        # Old pins remain independent of the mutable work database.
        for n in (81, 45):
            pin = json.loads((out / f"pin-{n}").read_bytes())
            check(Directory(lake, pin).count == n, "old pin moved")
    (out / "rewrite.json").write_bytes(encode(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.root.resolve(), args.out.resolve())
