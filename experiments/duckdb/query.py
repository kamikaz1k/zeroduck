"""Count non-null signed integers greater than or equal to a threshold."""
import argparse
import json
from pathlib import Path
import struct
import subprocess

import duckdb

ROOT = Path(__file__).resolve().parents[2]
CODE = "".join((ROOT / "kernels/count_ge.hex").read_text().split())
BATCH = 4096 // 8 - 1  # One signed 64-bit word holds the threshold.


def count_ge(path, column, threshold):
    if not -(2**63) <= threshold < 2**63:
        raise ValueError("threshold must fit a signed 64-bit integer")
    total = 0
    with duckdb.connect() as db:
        path = Path(path).resolve(strict=True)
        table = db.read_parquet(str(path))
        if column not in table.columns:
            raise ValueError(f"choose a column from {table.columns}")
        if str(table.types[table.columns.index(column)]) not in {
            "TINYINT", "SMALLINT", "INTEGER", "BIGINT"
        }:
            raise ValueError("choose a signed integer column")
        identifier = column.replace('"', '""')
        cursor = db.execute(f'SELECT "{identifier}" FROM read_parquet(?)', [str(path)])
        while rows := cursor.fetchmany(BATCH):
            values = [value for (value,) in rows if value is not None]
            if not values:
                continue
            data = struct.pack(f"<{len(values)+1}q", threshold, *values)
            run = subprocess.run(
                [ROOT / ".tools/zero", "run-leaf", "--target", "linux-aarch64",
                 "--code-hex", CODE, "--stdin-hex", data.hex()],
                capture_output=True, text=True,
            )
            if run.returncode:
                raise RuntimeError(run.stderr or run.stdout)
            report = json.loads(run.stdout)
            if not report.get("verified") or report.get("outcome") != "returned":
                raise RuntimeError(report)
            total += int(report["resultDec"])
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("column")
    parser.add_argument("--gte", type=int, required=True)
    args = parser.parse_args()
    try:
        print(count_ge(args.file, args.column, args.gte))
    except (ValueError, OSError, duckdb.Error, RuntimeError) as error:
        parser.error(str(error))
