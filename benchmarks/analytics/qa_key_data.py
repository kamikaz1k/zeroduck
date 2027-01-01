"""Reproducible mixed-cardinality input for end-to-end grouping timings."""

import random
import sys
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_codes import producer
from qa_join_study import PROGRAMS
from qa_layout import describe
from qa_oracle import reference
from qa_publish import publish
from r2_pages import Local, digest, encode

CASES = {
    "integer": "n",
    "tiny": "short_key",
    "repeated": "label",
    "plain": "uncoded",
    "pair": "label, short_key",
    "many": "sparse_key",
    "coded_many": "sparse_dict",
}


def blocks(folder):
    rng = random.Random(5079)
    labels = pa.array([f"region/product/{i:05}/returns" for i in range(1024)])
    sparse = pa.array([f"prefix/matching/path/{i:05d}" for i in range(30000)])
    short = pa.array([f"k{i:03d}" for i in range(256)])
    for i in range(4):
        # Encounter order, hence on-disk IDs, varies between groups. The
        # two columns of identical text expose the cost of interning PLAIN.
        rows = 262144
        values = [rng.getrandbits(10) for _ in range(rows)]
        ids = pa.array(values, pa.int32())
        text = labels.take(ids)
        rare = sparse.take(pa.array(rng.choices(range(30000), k=rows), pa.int32()))
        table = pa.table(
            {
                "n": ids,
                "short_key": short.take(
                    pa.array([x % 256 for x in values], pa.int32())
                ),
                "label": text,
                "uncoded": text,
                "sparse_key": rare,
                "sparse_dict": rare,
            }
        )
        path = folder / f"block-{i}.parquet"
        pq.write_table(
            table,
            path,
            compression="snappy",
            row_group_size=65536,
            use_dictionary=["n", "short_key", "label", "sparse_dict"],
            store_schema=False,
        )
        raw = path.read_bytes()
        fields, _, groups = describe(raw, "t", 1)
        assert len(groups) == 4 and [f[0] for f in fields] == table.column_names
        for _, chunks in groups:
            assert [{p[4] for p in c[-1]} for c in chunks] == [{1, 2}] * 3 + [
                {0}
            ] * 2 + [{1, 2}]
        yield path


def prepare(folder):
    folder.mkdir(parents=True)
    lake = Local(folder / "objects")
    paths = list(blocks(folder))
    with producer(PROGRAMS) as codes:
        pin, meta = publish(lake, paths, "t", 1, codes, folder=folder)
        (folder / "t.json").write_bytes(encode(pin))
    oracle = {}
    with duckdb.connect(
        config={"threads": 1, "memory_limit": "192MiB", "max_temp_directory_size": "0B"}
    ) as db:
        db.read_parquet([str(p) for p in paths]).create_view("t")
        for name, key in CASES.items():
            keys = "1, 2" if name == "pair" else "1"
            sql = (
                f"SELECT {key}, COUNT(*) AS hits FROM t GROUP BY {keys} "
                f"ORDER BY hits DESC, {keys} LIMIT 12"
            )
            oracle[name] = reference(db, sql)
        assert oracle["repeated"]["rows"] == oracle["plain"]["rows"]
        assert oracle["many"]["rows"] == oracle["coded_many"]["rows"]
    fixture = {
        "version": duckdb.__version__,
        "tables": {"t": [digest(p.read_bytes()) for p in paths]},
        "oracle": oracle,
        "meta": {"t": meta},
        "pyarrow": pa.__version__,
    }
    (folder / "fixture.json").write_bytes(encode(fixture))
    for p in paths:
        p.unlink()
    print("Generated", meta["rows"], "rows", meta["size"], "bytes", list(oracle))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable the layout checks")
    prepare(Path(sys.argv[1]))
