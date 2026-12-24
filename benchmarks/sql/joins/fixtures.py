"""Stage the independent dimension tables and the existing cache experiment."""
from hashlib import sha256
from pathlib import Path
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
SCALE = ROOT/".build/join-tests/scale"


def make(folder):
    # Code assignments are artificial. The original fact shards are immutable.
    for name, count in (("zones", 266), ("promos", 51), ("regions", 2000), ("multi", 266)):
        rows = [(k, None if k % 23 == 0 else k % 17 - 8) for k in range(count)]
        if name == "multi":
            # Both identical and different attributes for the same key.
            rows += rows[::3] + [(k, -7) for k in range(0, count, 5)]
        rows.append((None, 42))
        table = pa.table({n: pa.array(c, pa.int32()) for n, c in zip(("dk", "attr"), zip(*rows))})
        pq.write_table(table, folder/f"{name}.parquet", compression="snappy")
    for size in (256, 131072):
        files = [f"d{size}.parquet"]
        for layout in (("random",) if size == 256 else ("random", "ordered", "miss")):
            files += [f"{layout}{size}-{i}.parquet" for i in range(8)]
        for file in files:
            if not (SCALE/file).is_file():
                sys.exit("Prepare the scale fixtures with .venv/bin/python tests/join_scale.py")
            shutil.copyfile(SCALE/file, folder/file)
    for sf in (1, 10):
        for name in [f"supplier{sf}.parquet"] + [f"sf{sf}-{i}.parquet" for i in range(10)]:
            file = SCALE.parent/"tpch"/name
            if not file.is_file():
                sys.exit("Prepare the relational projections with .venv/bin/python benchmarks/sql/joins/tpch.py")
            shutil.copyfile(file, folder/name)
    for p in sorted(folder.glob("*.parquet")):
        print(sha256(p.read_bytes()).hexdigest(), " " + p.name)


if __name__ == "__main__":
    make(Path(sys.argv[1]))
