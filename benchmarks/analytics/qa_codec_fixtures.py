"""Real Zstd V1 pages and full-file DuckDB answers for the analytical reader."""

import sys
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from qa_codes import producer
from qa_fixtures import Q1, sales_file
from qa_layout import describe
from qa_oracle import reference
from qa_publish import publish
from r2_pages import Local, encode

QUERIES = (
    Q1,
    (
        "select product_category, count(*), sum(revenue) from sales "
        "where region in ('US','UK','US') and starts_with(extra,'k/') group by 1"
    ),
    (
        "select region, count(*), count(unpriced), sum(unpriced), min(price), max(row_id) "
        "from sales where region is null or contains(extra,'afé') group by 1 order by 1"
    ),
    (
        "select row_id, region, product_category, account from sales "
        "where product_category in ('','南') or product_category is null"
    ),
)


def fixtures(folder):
    paths = [folder / f"codec-{i}.parquet" for i in range(4)]
    with duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"}) as db:
        for i, path in enumerate(paths):
            raw = sales_file(i, 2048, 2, clustered=True)
            table = pq.ParquetFile(pa.BufferReader(raw)).read(use_threads=False)
            # Cross a 128 KiB Zstd block boundary on a predicate column.
            extra = pc.binary_repeat(table["extra"], 32)
            table = table.set_column(table.column_names.index("extra"), "extra", extra)
            if i == 3:
                db.register("source_rows", table)
                db.execute(
                    "copy source_rows to ? (format parquet, compression zstd, "
                    "compression_level 7, row_group_size 2048)",
                    [str(path)],
                )
                continue
            codecs = dict.fromkeys(table.column_names, "zstd")
            if i == 2:
                codecs.update(revenue="NONE", quantity="snappy")
            pq.write_table(
                table,
                path,
                row_group_size=2048,
                compression=codecs,
                compression_level={
                    k: (-2, 3, 12)[i] for k, v in codecs.items() if v == "zstd"
                },
                use_dictionary=i != 0,
                dictionary_pagesize_limit=32 if i == 2 else 1 << 20,
                data_page_size=2048 if i else 1 << 20,
                write_batch_size=64,
                store_schema=False,
            )
        db.read_parquet([str(p) for p in paths]).create_view("sales")
        cases = [reference(db, sql) for sql in QUERIES]

    # Assert the actual layouts. A writer changing its dictionary heuristics
    # must not silently turn the fallback test into a plain-only scan.
    for path, kinds in zip(paths, ({0}, {1, 2}, {0, 1, 2}, {1, 2}), strict=True):
        fields, _, groups = describe(path.read_bytes(), "sales", 1)
        chunks = dict(zip((name for name, _ in fields), groups[0][1], strict=True))
        codec, pages = chunks["product_category"][4:]
        assert codec == 2 and {p[4] for p in pages} == kinds, path
        if path == paths[0]:
            assert max(p[2] for p in chunks["extra"][5]) > 128 << 10
        if path == paths[2]:
            assert {part[4] for part in chunks.values()} == {0, 1, 2}

    buf = pa.BufferOutputStream()
    pq.write_table(table.slice(0, 1), buf, compression="gzip")
    try:
        describe(buf.getvalue().to_pybytes(), "sales", 1)
    except ValueError as exc:
        assert "column codec" in str(exc), exc
    else:
        raise AssertionError("unsupported GZIP accepted")
    return paths, cases


if __name__ == "__main__":
    folder, root = map(Path, sys.argv[1:])
    files, cases = fixtures(folder)
    with producer(root) as codes:
        pin, _ = publish(
            Local(folder / "objects"), files, "sales", 1, codes, folder=folder
        )
    (folder / "codecs.json").write_bytes(encode({"pin": pin, "cases": cases}))
