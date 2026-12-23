"""Optional untimed correctness replay on local data. Never prints string values."""
from collections import Counter
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import json

import duckdb
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / ".build/real"
RESULTS = ROOT / "benchmarks/results"
DIRS = {"hits": "hits", "taxi": "yellow_narrow", "balanced": "sf10/balanced",
        "projected-snappy": "projected-snappy", "hits_narrow": "hits_narrow"}


def inputs():
    files = {k: [] for k in DIRS}
    for manifest in [RESULTS / "vm/files.sha256", RESULTS / "arm-scan/apple-holdout.sha256"]:
        for line in manifest.read_text().splitlines():
            digest, name = line.split()
            group, leaf = Path(name).parts[-2:]
            if group not in DIRS:
                continue
            p = DATA / DIRS[group] / leaf
            with p.open("rb") as f:
                assert file_digest(f, "sha256").hexdigest() == digest, p
            files[group].append(str(p))
    counts = [len(set(group)) for group in files.values()]
    assert counts == [100, 12, 12, 8, 8] == list(map(len, files.values()))
    return files


def answers():
    with (HERE / "queries.csv").open() as f:
        return {r["case"]: r["answer_sha256"] for r in csv.DictReader(f)}


def check(key, rows, expected):
    # Results here are numeric, ASCII hex or NULL. These need no CSV quoting.
    encoded = [",".join("NULL" if v is None else str(v) for v in row) + "\n" for row in rows]
    if key.startswith("report-"):
        assert len(rows) == 10
        assert all(r[-1] >= s[-1] for r, s in zip(rows, rows[1:]))
        encoded.sort()  # Match the four reports with unspecified tie ordering.
    actual = sha256("".join(encoded).encode("ascii")).hexdigest()
    assert actual == expected[key], (key, actual, expected[key])


def arrow_checks(paths, expected):
    counts = Counter()
    summary = Counter(rows=0, google=0, url_nulls=0, url_bytes=0, indexed_chunks=0,
                      ad_nulls=0, ad_compressed_bytes=0, url_compressed_bytes=0)
    for path in paths:
        f = pq.ParquetFile(path, page_checksum_verification=True)
        for i in range(f.num_row_groups):
            rg = f.metadata.row_group(i)
            for col, label in [("URL", "url"), ("AdvEngineID", "ad")]:
                chunk = rg.column(f.schema.names.index(col))
                summary[label + "_compressed_bytes"] += chunk.total_compressed_size
                summary["indexed_chunks"] += int(chunk.has_column_index)
        for part in f.iter_batches(columns=["AdvEngineID", "URL"], batch_size=32768):
            ids, urls = part.columns
            assert pa.types.is_binary(urls.type)
            # Verify the text interpretation used by DuckDB on these particular inputs.
            pc.cast(urls, pa.string(), safe=True).validate(full=True)
            summary["rows"] += len(part)
            summary["url_nulls"] += urls.null_count
            summary["ad_nulls"] += ids.null_count
            summary["url_bytes"] += pc.sum(pc.binary_length(urls)).as_py() or 0
            summary["google"] += pc.sum(pc.match_substring(urls, pattern=b"google")).as_py() or 0
            for item in pc.value_counts(ids).to_pylist():
                if item["values"] not in (None, 0):
                    counts[item["values"]] += item["counts"]
    assert summary["rows"] == 99_997_497
    summary["nonzero_ad"] = sum(counts.values())
    summary["nonzero_groups"] = len(counts)
    check("adcount", [(summary["nonzero_ad"],)], expected)
    check("adgroups", sorted(counts.items(), key=lambda p: (-p[1], p[0])), expected)
    check("google100", [(summary["google"],)], expected)
    return dict(summary)


def sql_queries():
    # Independently express the supported queries. Keep raw BYTE_ARRAY values
    # as BLOB for grouping. Decode as text only for literal substring search.
    for key, src, col, measure, limit in [
        ("taxi", "taxi", "PULocationID", "cents", 100),
        ("regions", "hits_narrow", "RegionID", "width_px", 100),
        ("lineitem", "balanced", "quantity", "cents", 25),
    ]:
        yield key, (f"SELECT count(*), sum({measure}), count({measure}), min({measure}), "
                    f"max({measure}), concat(sum({measure}), '/', count({measure})) "
                    f"FROM {src} WHERE {col} < {limit}")
    yield "adcount", "SELECT count(*) FROM hits WHERE AdvEngineID <> 0"
    yield "adgroups", ("SELECT AdvEngineID, count(*) n FROM hits WHERE AdvEngineID <> 0 "
                       "GROUP BY AdvEngineID ORDER BY n DESC, AdvEngineID")
    for col in ("URL", "Title", "MobilePhoneModel"):
        yield col, f"SELECT count(*) FROM projected WHERE octet_length({col}) > 0"
    for key, col in [("original37", "URL"), ("original38", "Title")]:
        yield key, (f"SELECT '0x' || hex({col}), count(*) n FROM hits WHERE CounterID = 62 "
                    "AND EventDate BETWEEN 15887 AND 15917 AND DontCountHits = 0 AND IsRefresh = 0 "
                    f"AND octet_length({col}) > 0 GROUP BY {col} ORDER BY n DESC LIMIT 10")
    yield "users100", "SELECT count(DISTINCT UserID) FROM hits"
    yield "phrases100", "SELECT count(DISTINCT SearchPhrase) FROM hits"
    yield "top100", ("SELECT '0x' || hex(SearchPhrase), count(*) n FROM hits "
                     "WHERE octet_length(SearchPhrase) > 0 GROUP BY SearchPhrase ORDER BY n DESC LIMIT 10")
    yield "google100", "SELECT count(*) FROM hits WHERE contains(decode(URL), 'google')"
    yield "report-Q9-100", ("SELECT RegionID, count(DISTINCT UserID) n FROM hits "
                            "GROUP BY RegionID ORDER BY n DESC LIMIT 10")
    for key, col in [("report-Q11-100", "MobilePhoneModel"), ("report-Q14-100", "SearchPhrase")]:
        yield key, (f"SELECT '0x' || hex({col}), count(DISTINCT UserID) n FROM hits "
                    f"WHERE octet_length({col}) > 0 GROUP BY {col} ORDER BY n DESC LIMIT 10")
    yield "report-Q15-100", ("SELECT SearchEngineID, '0x' || hex(SearchPhrase), count(*) n FROM hits "
                             "WHERE octet_length(SearchPhrase) > 0 GROUP BY SearchEngineID, SearchPhrase "
                             "ORDER BY n DESC LIMIT 10")


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    files = inputs()
    expected = answers()
    arrow = arrow_checks(files["hits"], expected)
    assert [k for k, sql in sql_queries()] == list(expected)
    replayed = []
    with TemporaryDirectory(dir=ROOT / ".build") as tmp, duckdb.connect(config={
            "threads": 4, "memory_limit": "3GB", "temp_directory": tmp}) as db:
        db.execute("SET parquet_use_page_index = false")
        db.execute("SET disabled_optimizers = 'filter_pushdown'")
        for k, paths in files.items():
            db.read_parquet(paths).create_view("projected" if k == "projected-snappy" else k)
        for k, sql in sql_queries():
            check(k, db.execute(sql).fetchall(), expected)
            replayed.append(k)
    print(json.dumps(dict(duckdb=duckdb.__version__, pyarrow=pa.__version__,
                          files_checked=sum(map(len, files.values())), arrow=arrow,
                          arrow_answers=["adcount", "adgroups", "google100"],
                          duckdb_no_pushdown_no_page_index=replayed), indent=2))


if __name__ == "__main__":
    main()
