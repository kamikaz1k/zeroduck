"""Build tiny physical inputs for the offline peer gate, with a direct SQL oracle."""

import sys
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from fixtures import SCHEMA
from oracle import reference
from r2_pages import write_ticket

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "platforms"))
from relation_matrix import Query


def prepare(root):
    lo, hi = -(1 << 31), (1 << 31) - 1
    # Deliberately asymmetric tables and columns. Swapping column names
    # or accidentally sharing one input changes the matching multiset.
    data = {
        "t": [
            [(1, 7, 42)] * 5 + [(42, 7, -3)] * 4 + [(lo, 7, hi), (None, 7, None)],
            [(-3, 7, 1)] * 7 + [(42, 7, -3)] * 4 + [(hi, 7, lo), (1, 7, None)],
        ],
        "u": [
            [(42, 7, 42)] * 6 + [(lo, 7, -3), (1, 7, hi), (None, 7, 42)],
            [(1, 7, -3)] * 3 + [(hi, 7, lo), (-3, 7, None), (None, 7, None)],
        ],
    }
    rows = []
    with duckdb.connect(config={"threads": 1}) as db:
        for name, files in data.items():
            paths = []
            for i, values in enumerate(files):
                # Same file, second group with the wrong key and missing key.
                path = root / f"{name}{i}.parquet"
                with pq.ParquetWriter(
                    path,
                    SCHEMA,
                    compression="snappy",
                    store_schema=False,
                    use_dictionary=bool(i),
                ) as writer:
                    for group in (values, [(42, 8, 42), (42, None, 42)]):
                        writer.write_table(
                            pa.table(list(map(list, zip(*group))), schema=SCHEMA)
                        )
                paths.append(str(path))
            db.from_parquet(paths).create_view(name)
        for base in range(1, 16):
            for columns in [0, 16] if base < 4 else [0, 16, 32, 48]:
                other = "u" if base in (6, 7, 9, 11, 13, 15) else ""
                limit = 2 if base in (14, 15) else 0
                sql = Query(
                    "t", base + columns, 7, 7 if base >= 4 else 0, limit, other
                ).sql
                rows.append(dict(sql=sql, answer=reference(db, sql)))
    write_ticket(root / "staged.json", rows)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
