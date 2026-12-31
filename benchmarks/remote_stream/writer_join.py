"""Publish a skewed two-filter Iceberg fixture and an independent source manifest."""

import argparse
from hashlib import sha256
from pathlib import Path
from shutil import disk_usage

import pyarrow as pa
import pyarrow.parquet as pq
from ice_guest import guest
from ice_writer import Writer, export
from r2_pages import check, write_ticket
from writer_data import Lake
from writer_fixture import SCHEMA, TABLE, catalog, path_for


def make(folder):
    check(disk_usage(folder.parent).free > (36 << 30), "fixture disk reserve")
    folder.mkdir(exist_ok=False)
    for i in range(256):
        (folder / "data" / f"{i:02x}").mkdir(parents=True)
    c = catalog(folder)
    c.create_namespace("stream")
    table = c.create_table(TABLE, schema=SCHEMA, properties={"format-version": "2"})
    paths = []
    manifest = []
    # One hot key in every selected group per side, 50% overlap among the
    # other keys. NULL rows occur on both sides but never match each other.
    for i in range(32):
        keys = list(range(8192 * i, 8192 * (i + 1)))
        out = pa.BufferOutputStream()
        with pq.ParquetWriter(
            out,
            SCHEMA,
            compression="snappy",
            store_schema=False,
            use_dictionary=["feature_id"],
            data_page_version="1.0",
        ) as w:
            for feature, cells in [
                (-7, [None] * 17 + [-1] * 512 + keys + keys[::64]),
                (
                    9,
                    [-1] * 256 + [None] * 23 + keys[::2] + [-2 - v for v in keys[1::2]],
                ),
                (57, keys),
            ]:
                w.write_table(
                    pa.table(
                        [cells, [feature] * len(cells), [i] * len(cells)], schema=SCHEMA
                    )
                )
        raw = out.getvalue().to_pybytes()
        h = sha256(raw).hexdigest()
        path = path_for(folder, h)
        with path.open("xb") as f:
            f.write(raw)
        paths.append(path.as_uri())
        manifest.append(h)
    write_ticket(folder / "originals", manifest)
    table.add_files(paths, check_duplicate_files=False)
    with guest("build") as builder, guest("post") as fold:
        lake = Lake(folder / "pages", folder / "data")
        writer = Writer(folder / "state.sqlite", lake, builder, fold)
        pin, receipt = writer.publish(table)
        check(receipt["files"] == receipt["opened"] == 32, "fixture is incomplete")
        export(folder / "pin", pin)
        print("32-file join fixture", receipt, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    make(parser.parse_args().folder.resolve())
