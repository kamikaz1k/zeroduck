# How DuckDB can use a secondary index before it reads Parquet

28 December 2026 · [SQL reproducer](../../census/duckdb-index-probe.sql) · [HTTP observations](duckdb-index-probe.csv) · [Earlier R2 study](PARTITIONS.md)

**DuckDB can do the lookup inside the database.** We stored one row for
each distinct (feature ID, file, row group) in a local DuckDB table. A
native adaptive radix tree (ART) indexes the feature ID in that table.
A view joins it to Parquet on all three columns. This lets a user write
ordinary SQL. Our experiment used DuckDB 2.0.1's Linux ARM64 CLI and no
Python or temporary Parquet projections.

```sql
SELECT count(*), sum(value_count)
FROM with_lookup
WHERE feature_id = 10001;
```

DuckDB found three entries in the lookup table and passed filters to
[its Parquet reader](https://github.com/duckdb/duckdb/blob/v2.0.1/test/sql/copy/parquet/parquet_virtual_file_row_group_number.test#L81-L121).
The native index is on the **local lookup table**. The view explicitly
connects that table to external files. A separate query against
`read_parquet` alone has no reason to consult this index.

## What the plugins do

| Example | How a query reaches the index | What we verified |
|---|---|---|
| [Spatial](https://duckdb.org/docs/2.0/core_extensions/spatial/r-tree_indexes) | An optimizer rule recognizes a spatial predicate, estimates selectivity and can substitute an R-tree scan. It keeps the exact predicate above the scan. | Ran on 100,000 points. A small rectangle used the R-tree, a table-wide rectangle used a sequential scan. Inserting a point changed the small count from 4 to 5. |
| [VSS](https://duckdb.org/docs/2.0/core_extensions/vss) | An eligible distance sort and limit become an approximate HNSW search on a DuckDB table. | Ran on 10,000 vectors. The plan included an HNSW index scan. Approximate retrieval cannot decide exact row-group exclusion. |
| [FTS](https://duckdb.org/docs/2.0/core_extensions/full_text_search) | Call the generated `match_bm25` macro. Incremental maintenance is opt-in and needs a non-null document ID. | Ran inserts and a delete. The default index missed an insert. A fresh index with `incremental=1` reflected the next insert and deletion. |
| [Lance](https://github.com/lance-format/lance-duckdb/blob/main/src/lance_scan.cpp#L2024-L2080) | DuckDB pushes filters to the extension. If a filtered column has a scalar index, the extension can choose the dataset scanner that can exploit it. | Source review. Closest match for automatic selection on external storage. Requires Lance datasets. |
| [ROOT4DuckDB](https://duckdb.org/community_extensions/extensions/root) | Build a separate index with `root_build_index`. Pass that index to `read_root_dataset` and keep the filter in SQL. Its [task planner](https://github.com/LordVitiate/root4duckdb/blob/main/src/dataset/root_dataset_task_planner.cpp#L278-L348) can reject blocks using statistics and Bloom filters. | Source review. Closest match for indexing existing files. It reads CERN ROOT data. |
| [DuckIR](https://github.com/cwida/DuckIR/blob/main/docs/MAINTENANCE.md) | Maintains local vector indexes per DuckDB row group. Inserts can wait for the first search or an explicit sync. Deletes use tombstones and local compaction. | Source review. Useful model for measuring lag through the first affected query. The [extension is alpha](https://duckdb.org/community_extensions/extensions/duckir). |

For Iceberg, [DuckDB's reader](https://github.com/duckdb/duckdb-iceberg/blob/v2.0-cyanoptera/src/planning/iceberg_multi_file_list.cpp#L103-L165)
passes predicates into [partition and file-statistics checks](https://github.com/duckdb/duckdb-iceberg/blob/v2.0-cyanoptera/src/planning/pruning/iceberg_file_pruner.cpp#L193-L320).
DuckLake records [per-file column bounds](https://ducklake.select/docs/stable/specification/tables/ducklake_file_column_stats)
and [lists general indexes as unsupported](https://ducklake.select/docs/stable/duckdb/unsupported_features).
I found no ready-made equivalent in the extensions reviewed that maps
a scalar key to exact live groups across a changing Iceberg table using
our existing R2 index.

## What crossed the wire

Eight original Census files, 0038–0045, 256 row groups. The earlier
dashboard walkthrough uses a later compacted snapshot with different
physical locations. This is a separate control using loopback HTTP
inside the isolated VM. DuckDB's signed [httpfs](https://duckdb.org/docs/2.0/core_extensions/httpfs/https)
issued ranges directly against the original bytes. A temporary server
counted HEADs, GETs and response body bytes. It had no knowledge of keys,
row groups or SQL. No cloud requests or R2 timings are included here.

| Feature | Count, sum | Scan | Indexed view | Exact file and group pairs |
|---|---|---:|---:|---:|
| 6975 | 1, 1 | 256 groups · 258.92 MB | 1 · 1.57 MB | 1 · 1.50 MB |
| 10001 | 3, 7 | 256 · 259.17 MB | 6 · 9.58 MB | 3 · 4.84 MB |
| 8723 | 9040, 27182 | 256 · 382.28 MB | 256 · 382.28 MB | 256 · 382.28 MB |
| 22301 | 0, NULL | 0 · 524 KB | 0 · 524 KB | 0 · 0 B |

Four threads, fresh CLI connection per read, one observation per cell.
The one-thread control chose the same numbers of groups for all twelve
cells. HTTP prefetch and request sizes varied. We counted response bodies
including footers, excluding HTTP headers, local index I/O, index build
and view creation. No latency ratio follows from these byte counts.

**Why six groups for three matches?** The DuckDB profile for the view
showed a native index scan on `postings` and two separate filters on
Parquet. The filename list had three entries. The row group list had
two. These tests let all six combinations through. The final join
checked the actual pairs and kept the result correct.

| File | Group 5 | Group 14 |
|---|---|---|
| 0042 | match | extra read |
| 0043 | extra read | match |
| 0045 | match | extra read |

The exact control uses two SQL steps. It generates one scan per matching
file with that file's group list, then runs the resulting SQL with
`query()` and checks the original feature filter. This saves **49.4%**
of bytes compared with the indexed view here. For 6975 the extra saving
is 4.2%. The broad key saves zero. An empty list gives the exact control
enough information to skip even the footers. This requires complete,
current coverage.

A separate one-thread check joined the index to every file independently
and combined the branches with `UNION ALL` (`per_file` in the CSV).
That read 225 groups for 6975 and 163 for 10001. Empty join inputs did
not prevent reads in those branches. Resolving the candidate files
before opening them matters.

## Build cost and correctness limits

The eight Parquet files hold 133,546,103 rows in 381,844,127 bytes.
Three fresh on-disk builds used four threads to read the local files,
deduplicate the three columns, build the ART and checkpoint. The lookup
stored 3,778,424 triples with a loopback URL in the filename field.

| Run | Distinct triples | ART | Checkpoint | DuckDB file |
|---|---:|---:|---:|---:|
| 1 | 1.947 s | 0.488 s | 0.001 s | 117,977,088 B |
| 2 | 1.292 s | 1.128 s | 0.003 s | 118,239,232 B |
| 3 | 1.707 s | 0.595 s | 0.001 s | 118,239,232 B |

Median total **2.42 s**. The database containing both the triples and
their ART occupied about 31% of the original compressed files. This is
a cost of this particular layout. A compact file identifier could change
it. These builds exclude network reads, uploads, snapshot checks and
compaction. They cannot establish a speedup versus ZeroLang's builder.

The SQL view is safe only for this frozen input. Triples must be unique
or an inner join can multiply rows. Missing entries can hide real matches.
An Iceberg integration must pin the snapshot, honor deletes or explicitly
reject unsupported semantics, ignore retired files and scan every
uncovered group until its index arrives. Keep the actual row predicate.

## Reproduce the plans

With the original files staged in the project VM, run the following from
the repository root. The script uses a temporary in-memory database and
local files, so it reproduces the answers, filters and group counts.
It does not create a network service. The default key is 10001.

```sh
container exec -i zerolang-parquet sh -c \
  'cd /store/parquet/census && exec /store/parquet/duckdb -batch -bail -csv :memory:' \
  < benchmarks/census/duckdb-index-probe.sql
```

Set `probe_key` before loading the script to change the filter. For
example, start a fresh DuckDB CLI from a folder containing the same
`data/` files and run `SET VARIABLE probe_key = 6975;` before the
script. The JSON profiles report the Parquet groups actually scanned
and the separate lookup-table scan. Sum the Parquet counts across
branches. The HTTP version used the same name mapping with eight
explicit URLs, a previously built read-only database, and the views
already defined. The exact query used the matching local postings
before opening any URL.

## Implication for ZeroDuck

Start with a bound equality predicate and the pinned table version.
Return a list of files with a separate group mask for each. Let the
Parquet reader fetch those original column ranges and reapply the
filter. Bypass the index for scans that need everything. Expose which
route ran and the counts in the plan or trace.

The [R2 benchmark](PARTITIONS.md#four-sql-configurations-on-private-r2)
already preserved pairs through Python. Moving that choice into ZeroDuck
would remove orchestration and staging. Expect **roughly zero further
data-byte savings** if the same ranges are fetched. The 49.4% opportunity
above applies to the DuckDB view on the scattered example. The DuckDB
2.0.1 [C++ table function interface](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb/function/table_function.hpp#L490-L567)
exposes filter callbacks. The [C table function API](https://github.com/duckdb/duckdb/blob/v2.0.1/src/include/duckdb.h#L7916-L7932)
exposes projection pushdown and lacks the equivalent filter hook there.
A native DuckDB scanner and a ZeroLang-only ZeroDuck query path would be
separate integrations.
