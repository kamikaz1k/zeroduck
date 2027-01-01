"""Small real ClickBench projections. Test-only writers and answer witnesses."""

import argparse
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_layout import Header
from r2_pages import digest, encode

ROOT = Path(__file__).resolve().parents[2]
# Shard 1 contains CounterID=62. Keep two other shards to exercise pruning
# and fit the three original files plus DuckDB under the 400 MiB stage cap.
SPLITS = {
    "profile": (0, 41, 7, 85),
    "heldout": (19, 27, 54, 93),
    "original": (1, 33, 48),
}
QUERIES = {
    "q21": "SELECT COUNT(*) FROM t WHERE URL LIKE '%google%';",
    "path": "SELECT COUNT(*) FROM t WHERE URL LIKE '%/search%';",
    "q13": "SELECT SearchPhrase, COUNT(*) AS c FROM t WHERE SearchPhrase <> '' "
    "GROUP BY SearchPhrase ORDER BY c DESC LIMIT 10;",
    "q14": "SELECT SearchPhrase, COUNT(DISTINCT UserID) AS u FROM t WHERE SearchPhrase <> '' "
    "GROUP BY SearchPhrase ORDER BY u DESC LIMIT 10;",
    "q15": "SELECT SearchEngineID, SearchPhrase, COUNT(*) AS c FROM t WHERE SearchPhrase <> '' "
    "GROUP BY SearchEngineID, SearchPhrase ORDER BY c DESC LIMIT 10;",
    "q6": "SELECT COUNT(DISTINCT SearchPhrase) FROM t;",
    "q5": "SELECT COUNT(DISTINCT UserID) FROM t;",
}
TYPES = {
    "URL": pa.string(),
    "SearchPhrase": pa.string(),
    "UserID": pa.int64(),
    "SearchEngineID": pa.int32(),
}


def decoded(raw, col, codec):
    """Require equal encoded values and page boundaries before compression."""
    pos = (
        col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
    )
    end = pos + col.total_compressed_size
    pages = []
    while pos < end:
        header = Header(raw, pos, end)
        f = header.fields()
        assert f[1] in (0, 2)
        info = f[7 if f[1] else 5]
        pos = header.pos + f[3]
        body = pa.decompress(raw[header.pos : pos], f[2], codec=codec)
        pages.append([f[1], info[1], info[2], f[2], digest(body)])
    assert pos == end
    return pages


def oracle(db, sql):
    rows = db.execute(sql).fetchall()
    if " LIMIT " in sql and rows:
        # A tied last row need not agree by identity. Preserve every legitimate
        # key at or above the cutoff and compare the entire vector of ranks.
        stmt = sql.split(" ORDER BY ")[0]
        rank = "u" if " AS u " in stmt else "c" if " AS c " in stmt else "n"
        valid = db.execute(
            "SELECT * FROM (" + stmt + ") WHERE " + rank + " >= ? ORDER BY ALL",
            [rows[-1][-1]],
        ).fetchall()
        assert len(rows) == min(10, len(valid))
    else:
        valid = rows
    return {"sql": sql, "ranks": [r[-1] for r in rows], "allowed": valid}


def original(dest):
    """Preserve the source schema, compression, row groups and page choices."""
    files, paths = {}, []
    count = 0
    for shard in SPLITS["original"]:
        p = dest / f"snappy-{shard}.parquet"
        p.symlink_to(ROOT / f".build/real/hits/{shard}.parquet")
        f = pq.ParquetFile(p)
        sizes = {}
        for r in range(f.metadata.num_row_groups):
            group = f.metadata.row_group(r)
            for i, col in enumerate(f.schema_arrow.names):
                chunk = group.column(i)
                if col in TYPES or col in ("Title", "RegionID", "MobilePhoneModel"):
                    assert chunk.compression == "SNAPPY"
                    sizes[col] = sizes.get(col, 0) + chunk.total_compressed_size
        count += f.metadata.num_rows
        files[p.name] = {
            "sha": digest(p.read_bytes()),
            "size": p.stat().st_size,
            "chunks": sizes,
            "groups": f.metadata.num_row_groups,
        }
        paths.append(str(p))
    catalog = {
        name: sql
        for name, _, sql in (
            line.split("\t")
            for line in (ROOT / "benchmarks/sql/cases.tsv").read_text().splitlines()
        )
    }
    names = {
        "q5": "users100",
        "q6": "phrases100",
        "q9": "report-Q9-100",
        "q11": "report-Q11-100",
        "q13": "top100",
        "q14": "report-Q14-100",
        "q15": "report-Q15-100",
        "q21": "google100",
        "q37": "original37",
        "q38": "original38",
    }
    with duckdb.connect(
        config={"threads": 1, "memory_limit": "320MiB", "max_temp_directory_size": "0B"}
    ) as db:
        db.read_parquet(paths).create_view("t")
        cases = {k: oracle(db, catalog[v]) for k, v in names.items()}
        assert len(cases["q37"]["ranks"]) == len(cases["q38"]["ranks"]) == 10
    meta = {
        "files": files,
        "cases": cases,
        "split": "original",
        "rows": count,
        "pyarrow": pa.__version__,
        "duckdb": duckdb.__version__,
    }
    (dest / "strings.json").write_bytes(encode(meta))
    print("original", count, "rows,", sum(f["size"] for f in files.values()), "bytes")


def prepare(dest, split, rows):
    dest.mkdir(parents=True)
    if split == "original":
        return original(dest)
    files, inventory = {}, {}
    paths = []
    for shard in SPLITS[split]:
        f = pq.ParquetFile(ROOT / f".build/real/hits/{shard}.parquet")
        data = next(
            f.iter_batches(batch_size=rows, columns=list(TYPES), use_threads=False)
        )
        table = pa.table({name: data[name].cast(kind) for name, kind in TYPES.items()})
        assert table.num_rows == rows
        for codec in ("zstd", "snappy"):
            path = dest / f"{codec}-{shard}.parquet"
            pq.write_table(
                table,
                path,
                row_group_size=250000,
                compression=codec,
                use_dictionary=True,
                data_page_version="1.0",
                store_schema=False,
            )
            assert pq.read_table(path, use_threads=False).equals(table)
            raw = path.read_bytes()
            pf = pq.ParquetFile(path)
            sizes, signature = {}, []
            for i in range(pf.num_row_groups):
                group = pf.metadata.row_group(i)
                for j, name in enumerate(TYPES):
                    col = group.column(j)
                    sizes[name] = sizes.get(name, 0) + col.total_compressed_size
                    signature.append(decoded(raw, col, codec))
            assert signature == inventory.setdefault(shard, signature)
            files[path.name] = {
                "sha": digest(raw),
                "size": len(raw),
                "chunks": sizes,
                "pages": digest(encode(signature)),
            }
            if codec == "snappy":
                paths.append(str(path))
    with duckdb.connect(
        config={"threads": 1, "memory_limit": "320MiB", "max_temp_directory_size": "0B"}
    ) as db:
        db.read_parquet(paths).create_view("t")
        cases = {k: oracle(db, sql) for k, sql in QUERIES.items()}
    meta = {
        "files": files,
        "cases": cases,
        "split": split,
        "rows": rows * len(paths),
        "pyarrow": pa.__version__,
        "duckdb": duckdb.__version__,
    }
    (dest / "strings.json").write_bytes(encode(meta))
    print(split, meta["rows"], "rows,", sum(f["size"] for f in files.values()), "bytes")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable the fixture and page equivalence checks")
    parser = argparse.ArgumentParser()
    parser.add_argument("dest", type=Path)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--rows", type=int, choices=(250000, 500000), default=250000)
    args = parser.parse_args()
    prepare(args.dest, args.split, args.rows)
