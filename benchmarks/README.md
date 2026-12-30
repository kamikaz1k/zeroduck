# SQL on Parquet

For isolated local workers using real private R2, see the [S14 and S12
study](results/elastic/README.md) and [reproduction guide](elastic/README.md).
Workers return results directly. It separates the single reader, worker
count, lossless compression and recovery on attached disk from the earlier
experiment that saved all query state in R2. The
[S13 results](results/scatter/README.md) use local storage.

The [shared reader results](results/sql-compact/README.md) cover 18
primary queries, 14 additional queries and 18 joins against DuckDB 2.0.1.
All include parsing, planning and output. The [original SQL run](results/sql/README.md),
[bounded join study](results/sql-joins/README.md) and [buffered
comparison](results/sql-promotion/README.md) remain available.
See the [reproduction instructions](sql/README.md) or
[inspect each query on the dashboard](../PROGRESS.html#joinStudy).

## Remote streaming and index reads

[Measured results](results/remote_stream/README.md) · [Reproduce](remote_stream/README.md).
One pinned CELLxGENE version on R2 exercises range reads, filtering,
grouping and spill with the shared index on and off. A second R2 view
models the file count at 1 PB and tests the effect of scattering hits.
Only the fixture templates are reused. Every logical hit reaches SQL.
The [supported-size model](results/remote_stream/README.md#a-logical-petabyte-with-80-mb-files)
repeats 80.71 MB files across 12.5 million positions. It tests selective
queries with real R2 transfers and the complete range plan with Parquet
transfers disabled.

## Streaming file lists and grouped counts on disk

The [local study](results/stream/README.md) compared 32 configurations
with DuckDB 2.0.1. It includes 65,537 distinct files, one million
occurrences of a repeated file, full ranked outputs and forced spills
over 6,001,215 SF1 rows. The [reproduction guide](stream/README.md)
covers generated SQL, cancellation, scratch exhaustion, I/O faults and
proofs. The [raw timings](results/stream/runs.csv) include warm-ups.

## Small TPC-H samples and large index addresses

[Scale plan](../TPCH-PB-PLAN.md) · [Results](results/tpch/README.md) ·
[Reproduce](tpch/README.md) · [SF1 inventory](results/tpch/sf1-reference.json).
The local study includes 1,920 timed SQL answers, a bounded global-ID
reader, two external Lance maps, a stale-coverage replay and an independent
22-query DuckDB reference. Large addresses are simulated.

## MovieLens secondary indexes

[Four-way results](results/movielens/README.md) compare DuckDB and ZeroDuck
with and without a shared index. The study includes changing snapshots,
compactions and HTTP range counts. The [private MovieLens trial](results/movielens/PRIVATE-R2.md)
and [public orders trial](results/movielens/R2.md) measure the impact
of delayed index coverage on R2 reads.
The [reproduction guide](movielens/README.md)
includes a local dashboard and checks that run without the dataset.
These measurements are separate from the SQL suites above.

## Gigabyte-scale updates

The [live index experiments](census/STUDY.md) use a writer, two isolated
readers and real Iceberg commits. The [protocol](../INDEX-PROTOCOL.md)
explains coverage during lag, writer fencing and the limits of the
machine proofs. See the [five results](results/census/PROTOCOL.md)
for measured timing misses, R2 request budgets and the lost-reply tests.
The [offline checks](census/STUDY.md#offline-checks) recompute the
measurements and verify the dashboard against the saved evidence without a
bucket or a corpus.

The [CELLxGENE study](results/census/README.md) changes the unit from a
small ratings file to a job adding up to 3.65 GB. Compare the same four
reader configurations, writer-side capture, asynchronous rebuilding and
versioned index publication on private R2. The [protocol](census/README.md)
includes offline checks, recovery tests and a reproduction guide.

[Independent Iceberg indexing](results/census/ICEBERG.md) follows real
snapshot replacements on private R2. The study measures the delay from
commit to the first lookup by a separate process, with request and byte
counts for each participant. See the [protocol](census/README.md#private-iceberg-compaction).

[Reader capacity and update lag](results/census/CAPACITY.md) follows
both readers through the same five snapshots. It includes the original
resident path, a 4 MiB page cache, a coalescing writer, controlled
compactor replays and a [repeatable read check](census/README.md#bounded-index-and-read-controls).
Timing comparisons include SQL. Synthetic capacity checks cover the
index only.

[Partitioned index directories](results/census/PARTITIONS.md) compares
localized and scattered matches on the same private R2 snapshots. It holds
selectivity fixed in a separate four-group control. See the [reproduction
guide](census/README.md#partitioned-directory) for the evidence archive,
bounded writer and independent reader.

# Exact adaptive top-K and range pruning

Run `bash benchmarks/buckets.sh` with `checks`, `cost`, `small`, `full`
or `pageviews`. The default runs all five. See [setup and
interpretation](results/buckets/README.md) for the ClickBench comparisons,
memory limits, fallback tests and the subset of the page-view reports that
currently runs on the reader.

# Floating-point filters and high-cardinality keys

Run `bash benchmarks/numeric.sh` with `profile` for Q14 CPU samples and
capacity estimates, `numeric` for the taxi filter matrix, `keys` for
Q11/Q14/Q15, `urls` for the Q34 capacity check, or `apache` for the pinned
compatibility suite. The default runs all five. See the [setup, timings and limitations](results/numeric/README.md).

# DOUBLE, grouped measures and partitioned distinct

Run `bash benchmarks/double.sh taxi` for the original yellow files 01–08.
Use `groups` for ClickBench shards 0–7 or `all` for both studies, the
100-shard comparison, spill, capacity and Apache checks. See the
[results and reproduction notes](results/double/README.md).

# Byte predicates and storage comparison

Run `benchmarks/strings.sh` with the Linux ARM64 CLI and original ClickBench
shards 0–7. This runs the regression suite, parent CPU profile, codec
controls, reader comparisons and a separate host DuckDB storage study.
Allow several GiB for temporary storage. See [results](results/strings/README.md).

# Selective joins and string filters

Run `benchmarks/join.sh selective` for page preparation checks, timing,
memory sampling and broad join controls. Run `benchmarks/join.sh strings`
after preparing ClickBench shards 0–7. These compare the existing
single-table reader with the resident ARM64 DuckDB CLI.
See the [results and next experiments](results/selective/README.md).

# Profiling join builds and worker probes

Run `benchmarks/join.sh probe` for isolated dimension builds, separate
parent and child CPU samples, small and large keys, scheduling and output
controls and memory snapshots. See the [study](results/probe/README.md).
The baseline for this study is the previous worker-local reader in
`experiments/reduced*.hex`. The older `reduce` suite still compares against
the original per-key merge.

# Worker reduction for joins

Run `benchmarks/join.sh reduce` with the ARM64 DuckDB CLI in `.build/duckdb`.
It packs both readers and the original controls, checks results, regenerates
the inputs, measures memory and samples the parent before timing three arms.
See the [findings and limitations](results/reduce/README.md).

# Larger dimensions and grouped joins

[Locality study](results/join-scale/README.md) · [Results](results/join-scale/tables.md)

Run `benchmarks/join.sh` for both join readers or `benchmarks/join.sh scale`
for generated inputs, one and eight workers, memory and parent CPU sampling.

# First integer join

[Filtered join results](results/join/README.md) · [Raw timings](results/join/paired.csv) · [Memory](results/join/memory.csv)

Run `benchmarks/join.sh` to check the separate aggregate join executable.
Use `benchmarks/join.sh full` after preparing the public and lineitem inputs.

# Single-table checkpoint (v14)

[Full report](results/prejoin/README.md) · [Native Mac](results/prejoin/native.csv) · [Linux](results/prejoin/final.csv) · [Schedule comparison](results/prejoin/claims.csv)

The default reader now combines the common grouped comparison and hash
lookup. Choose `^` for shared row-group scheduling on highly skewed files.
Keep `+` for balanced lists. See [coverage limits](results/prejoin/final.tsv)
before relying on inputs from unfamiliar writers.

# Previous single-table assessment (v13)

[Native Apple Silicon and Linux ARM64](results/native/README.md) · [Native trials](results/native/paired.csv) · [Linux repeat](results/native/linux-repeat.csv)

The default stays at v13. Direct dictionary lookup helped Linux scans,
with mixed results on the Mac. The native test excludes file setup for
ZeroLang and uses the OS scheduler. Physical cache placement remains open.

# Cache layout and affinity (v13)

[Cache layout and affinity](results/cache/README.md) · [Paired results](results/cache/cache-final.csv) · [Build checks](results/cache/checks.log)

V13 halves the storage for grouped row references. On 100 ClickBench
files, grouping was 1.05× faster than v12 and 1.40× faster than DuckDB
in paired rounds. The closest result to 2× DuckDB was FHV NULL at
1.98×. Guest CPU pinning lost 32 of 42 equal-pool rounds, so the
default remains unpinned. Physical cluster placement is unverified.

# Dynamic width and file assignment (v12)

[Interleaved timings and profiles](results/scaling/README.md) ·
[Raw samples](results/scaling/interleaved.csv) · [Validation](results/scaling/checks.log)

The v12 reader removes the fixed flat-schema width and assigns work
dynamically. It was 1.75× faster than v10 on skewed files. The 100-shard
ClickBench scan and grouping reached 1.15× and 1.40× DuckDB in paired
rounds. Sparse taxi grouping lost seven of seven rounds. The closest
result to the target was FHV NULL at 1.92×. The earlier 2× NULL win did
not repeat consistently. The new interleaved harness alternates order
within each query and reports paired ratios to reduce timing bias.

# Historical real-file performance after profiling (v10)

[v10 single-table results](results/real/) · [100-shard ClickBench](results/click100/) ·
[Matched CPU profiles](results/profile/README.md) · [Prior reader](results/public/)

**Only the FHV NULL query reached 2× DuckDB**, both serially and in
parallel. All four parallel FHV queries improved 2.09–2.91× over v8.
On 100 ClickBench files the parallel scan was 1.11× faster than DuckDB
and grouping was 1.26× faster. DuckDB led on both parallel yellow taxi
queries, with the largest gap on grouping (73.00 versus 82.95 ms).

The target is half of DuckDB's elapsed time for each query at the
same worker ceiling. The speedup columns divide DuckDB time by
ZeroLang time. A value over 1× favors ZeroLang. The last column
compares the prior ZeroLang run with the new run on the same files.
That comparison spans two sessions. Use the same-session DuckDB
measurements for the head-to-head comparison.

Times are warm median milliseconds, one warm-up and seven measured
runs per setting. ZeroLang includes process setup. DuckDB 2.0.1 uses
its resident CLI wall timer, rounded to milliseconds. Both read the
same local files in a network-disabled ARM64 Docker container with
a 3 GiB memory limit on Apple Silicon. Final runs started after all
downloads completed. The [earlier optimization run](results/optimized/)
overlapped downloads and predates the last Snappy and vector changes.
Timing noise can dominate small differences.

| Query | Zero 1 | Duck 1 | Speedup | Zero ≤8 | Duck 8 | Speedup | Prior Zero ≤8 / current |
|---|---:|---:|---:|---:|---:|---:|---:|
| FHV zone | 82.63 | 129.00 | 1.56× | 20.91 | 30.00 | 1.43× | 2.25× |
| FHV grouped | 117.40 | 176.00 | 1.50× | 26.25 | 41.00 | 1.56× | 2.19× |
| FHV timestamp | 339.95 | 302.00 | 0.89× | 76.74 | 84.00 | 1.09× | 2.09× |
| FHV NULL | 72.98 | 158.00 | 2.16× | 18.93 | 40.00 | 2.11× | 2.91× |
| Yellow passengers | 281.07 | 298.00 | 1.06× | 57.34 | 55.00 | 0.96× | — |
| Yellow grouped | 408.13 | 424.00 | 1.04× | 82.95 | 73.00 | 0.88× | — |
| ClickBench 100 | 845.12 | 941.00 | 1.11× | 145.65 | 161.00 | 1.11× | — |
| ClickBench 100 grouped | 1139.71 | 1651.00 | 1.45× | 203.03 | 255.00 | 1.26× | — |
| ClickBench 8 | 68.06 | 74.00 | 1.09× | 16.53 | 20.00 | 1.21× | — |
| ClickBench 8 grouped | 99.51 | 132.00 | 1.33× | 19.41 | 31.00 | 1.60× | — |
| Projected yellow fares | 187.12 | 256.00 | 1.37× | 47.26 | 64.00 | 1.35× | 1.27× |
| Projected yellow grouped | 338.21 | 368.00 | 1.09× | 65.04 | 80.00 | 1.23× | 1.46× |
| Projected ClickBench 8 | 57.05 | 65.00 | 1.14× | 11.06 | 15.00 | 1.36× | 1.23× |
| Projected ClickBench 8 grouped | 77.45 | 108.00 | 1.39× | 14.95 | 23.00 | 1.54× | 1.29× |
| Projected yellow one file | 192.36 | 254.00 | 1.32× | 60.24 | 70.00 | 1.16× | 5.26× |
| Projected ClickBench one file | 55.49 | 63.00 | 1.14× | 11.04 | 15.00 | 1.36× | 6.75× |

### Files and workload

- FHV uses all 12 original NYC 2024 for-hire vehicle files, 17,630,326
  rows. The zone query selects pickup IDs below 100. The NULL query
  selects missing pickup IDs. The time query selects pickups from July
  1 onward. Drop-off IDs are the measure. Their sum is a checksum.
- Yellow uses all 12 original NYC 2024 yellow taxi files, 41,169,720
  rows. Pickup zone below 100 selects 6,805,040 trips. The passenger
  count was present for 5,787,152 of them and summed to 7,803,354.
  Two monthly files contain an entirely NULL passenger chunk. Handling
  an empty dictionary and zero-bit ID payload was necessary to read them.
  The projected fare query below remains a separate integer-cent workload.
- ClickBench 100 uses the [published partitioned dataset](https://github.com/ClickHouse/ClickBench),
  99,997,497 rows, 105 columns, 325 row groups and 13.73 GiB across
  100 files. ClickBench 8 uses the first eight. Both original-file
  queries select RegionID below 100 and aggregate ResolutionWidth.
  These are custom queries, not an official ClickBench score.
- Scans compute COUNT(*), SUM and COUNT(measure). Grouped queries also
  report the minimum, maximum and exact sum/count by filter key, sorted.
  The original wide files are read directly. The rows labeled projected
  are retained as controls for earlier experiments. Every timed CSV was
  checked, including every group, and the projected results were checked
  against the source. File inventories, hashes, exact SQL and trial
  samples are linked above.

### What changed

The [sampler](results/profile/) found 89.5% of baseline timestamp samples
inside Zstandard. The old decoder serialized four independent Huffman
streams. Interleaving five symbols per stream per refill reduced the
Huffman sample count from about 2,228 to 439. The remaining Zstandard
work centers on repeat offsets, sequence processing and copying literals.
The pickup timestamp column occupies 80.4 MB compressed, versus 4.6 MB
for pickup zone, with min/max statistics absent for the first seven months.
A timestamp comparison cannot safely prune those groups by filename.

Grouped execution now spends more than half of sampled CPU time in row
processing. Other changes include checked batch dictionary gathers,
vectorized masks and signed INT32 aggregation, fast NULL selection,
and a split by row group when only one path is supplied. Multi-file
queries still assign contiguous file ranges, so 12 files use six
workers. The 100-file run uses eight. A single file starts eight
workers even if fewer row groups are available.

### Reproduce

Run from the project root with the [test environment](../README.md).
The full command fetches and retains approximately 14 GiB. Reruns reuse
the files. Regenerate the summary from the saved results with the last
command.

```sh
benchmarks/table.sh
benchmarks/public.sh
benchmarks/public.sh full
benchmarks/profile.sh
.venv/bin/python benchmarks/compare_public.py
```

---

# Historical public baseline (v8, before profiling)

[Raw times](results/public/runs.csv) · [SQL and result hashes](results/public/runs.log) ·
[File inventory and SHA-256](results/public/files.tsv) · [Build checks](results/public/checks.log)

**DuckDB 2.0.1 won all four comparisons on the original 2024 NYC
for-hire vehicle files.** The closest result was the NULL filter.
The timestamp query missed the 2× single-thread target at 2.42×.
The synthetic results farther down this page did not predict this ranking.

### Original files

All 12 [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
regular FHV shards passed individually and together. These contain
17,630,326 rows in 191.9 MiB, seven fields and Zstandard compression.
Arrow 14 and 16 writers populated a column offset that the reader used
to assume was zero. The reader now parses its variable-length integer.
It still locates payloads from the data and dictionary page offsets.

| Predicate | Zero 1 | Zero up to 8 | Duck 1 | Duck 8 |
|---|---:|---:|---:|---:|
| Pickup zone < 100 | 227.94 | 47.07 | 122 | 30 |
| Same, grouped by zone | 281.02 | 57.62 | 142 | 35 |
| Pickup from July 1 onward | 715.30 | 160.73 | 295 | 82 |
| Missing pickup zone | 236.42 | 55.01 | 161 | 44 |

Scans return COUNT(*), SUM and COUNT of the drop-off zone ID. Summing
IDs serves as a checksum. Grouped queries add MIN, MAX and exact
SUM/COUNT, sorted by pickup ID. Of the 14,015,589 rows missing a pickup
zone, 11,237,576 had a drop-off zone. A 79.5% NULL rate makes this an
important test of independent validity masks. Timestamp filtering uses
epoch microseconds in ZeroLang and a timestamp literal in DuckDB.

### Adapted files

All 12 original yellow taxi shards (19 fields) and eight sampled
[ClickBench](https://github.com/ClickHouse/ClickBench) shards (105 fields)
returned exit 2 without output. Both exceed the 13-field reader limit.
These timings use identical **two-column Snappy projections** in both
engines. The extra preparation is excluded. The ClickBench sample uses
files 0–7 and custom queries. It is not a full ClickBench score.

| Data and query | Zero 1 | Zero up to 8 | Duck 1 | Duck 8 |
|---|---:|---:|---:|---:|
| Yellow taxi, 12 files | 296.38 | 59.96 | 245 | 53 |
| Yellow taxi, grouped | 492.55 | 95.00 | 355 | 67 |
| Yellow taxi, one file | 302.18 | 316.82 | 255 | 59 |
| ClickBench, 8 files | 72.60 | 13.62 | 62 | 14 |
| ClickBench, grouped | 105.23 | 19.28 | 103 | 22 |
| ClickBench, one file | 72.36 | 74.53 | 60 | 13 |

Yellow taxi covers 41,169,720 trips for 2024. We checked for sub-cent
fares before rounding to signed integer cents. Pickup zone < 100
selected 6,805,040 trips with 12,578,090,197 cents in fares. Direct
rewrites initially produced mixed optional and required schemas at the
July/August boundary. Materializing each projection before writing gave
uniform required fields. The ClickBench sample covers 8M rows and sums
screen width for RegionID < 100. Both grouped queries use the filter key.
Each adapted query was also verified against DuckDB on the original data.
Combining the shards changed row-group boundaries and file sizes slightly.
ZeroLang can assign only one worker to the combined file.

### Method and reproduction

The current `benchmarks/public.sh` runs the expanded suite above.
The first run downloads about 2 GiB. [Preparation](public_data.py) and
[the timing driver](public_trials.sh) run outside the reader. Reruns
use cached source files and write a new .build/public-run directory.
Use `.venv/bin/python benchmarks/public_report.py` to summarize saved runs.

Warm wall time in ms on native Linux ARM64 in Docker on Apple Silicon.
Each case has one discarded warm-up and seven measured runs per engine
and worker setting. ZeroLang includes executable startup. DuckDB uses
its resident CLI timer with millisecond resolution. Both run inside
the same container with a 3 GiB limit. ZeroLang worker order alternates.
DuckDB runs separately. Every result is compared in full, including
group ordering. Differences around a millisecond are inconclusive.
The timings do not measure cold storage, downloads or Docker launch.

# Historical synthetic assessment (v3–v7)

The strongest results are on multiple local files with balanced sizes.
A single large file still leaves seven workers idle. DuckDB can split
that file internally. The timings below are elapsed milliseconds on
native Linux ARM64 in Docker on Apple Silicon, using DuckDB 2.0.1.
They describe generated data and a specialized query shape.

## Shard count

[Raw timings](results/parallel/runs.csv) · [Resident timings and memory](results/parallel/runs.log) · [Driver](parallel.sh) · [Measured code](../engine/table-v3.hex)

100M rows, approximately 10% null buyer IDs and 20% null revenues,
one unused BIGINT column, 122880 rows per full row group. The filter
matches 45,004,891 rows. All file counts and codecs returned a sum
of 3,207,395,713 from 36,004,170 defined revenues.

```sql
SELECT count(*), sum(revenue), count(revenue)
FROM read_parquet('data/*.parquet') WHERE buyer >= 1000;
```

| Codec | Files | Zero 1 | Zero up to 8 | Duck 1 | Duck 8 | Duck default (10) |
|---|---:|---:|---:|---:|---:|---:|
| Uncompressed | 1 | 337 | 352 | 1117 | 379 | 248 |
| Uncompressed | 8 | 469 | 91 | 1341 | 374 | 226 |
| Uncompressed | 64 | 333 | 119 | 1724 | 243 | 294 |
| Snappy | 1 | 1097 | 1172 | 3630 | 499 | 627 |
| Snappy | 8 | 1162 | 248 | 2779 | 468 | 384 |
| Snappy | 64 | 1318 | 201 | 3006 | 559 | 563 |

Serial peak RSS fell from about 1036 MiB in the [initial sweep](results/table/)
to 25 MiB for the uncompressed one-file case after discarding scanned
mapped pages. Anonymous memory stayed around 6 MiB. Virtual reservations
are larger. One-file Snappy misses the 2× target against eight-thread
DuckDB when requesting eight workers, as only one can do the work.

## Grouped and selective queries

[Verified runs](results/final/) · [Query driver](group.sh) · [Measured code](../engine/table-v5.hex)

100M rows in eight Snappy files. The dictionary key has 100 distinct
values. Each column has 10% nulls with deliberately different positions.
Filtering on k < 50 matches 45M rows with 40M defined measures. The
grouped query sorts 50 keys and computes both counts, sum, min, max
and an exact ratio for the average. Every output row was compared.

| Null layout | Query | Zero 1 | Zero 8 | Duck 1 | Duck 8 |
|---|---|---:|---:|---:|---:|
| Scattered | k < 0 | 1.02 | 1.30 | 5.50 | 7.00 |
| Scattered | k < 50 | 1225 | 192 | 2375 | 358 |
| Scattered | Grouped | 1608 | 277 | 3183 | 423 |
| Clustered | k < 0 | 2.38 | 3.46 | 6.00 | 28.00 |
| Clustered | k < 50 | 1189 | 223 | 2201 | 305 |
| Clustered | Grouped | 1632 | 338 | 2948 | 443 |

When a group's minimum equals the cutoff, strict less-than cannot
match. Handling equality reduced the scattered no-match serial median
from [345 ms](results/group/) to 1.02 ms. This measures metadata
pruning. For smaller workloads the winner can change. At 10M rows
with clustered nulls, grouped execution took 117 ms versus DuckDB's
63 ms at eight workers. See the [earlier selectivity sweep](results/advanced/)
for 1M–100M rows before the pruning changes.

## Codec cost and memory

[Raw runs](results/codecs/) · [Measured code](../engine/table-v7.hex) · [Latest checks](results/table/checks.log)

A separate run repeated the same 100M-row query on eight files after
adding Zstandard. The working reader subsequently changed root metadata
validation. Use the numbers within this run for codec comparisons.

| Codec | File MiB | Zero 1 | Zero 8 | Duck 1 | Duck 8 | Duck 10 | Zero serial / tree MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Uncompressed | 1742 | 302 | 56 | 1371 | 209 | 187 | 25 / 134 |
| Snappy | 1082 | 1341 | 185 | 2808 | 618 | 498 | 31 / 195 |
| Zstandard | 537 | 3534 | 526 | 1914 | 407 | 321 | 38 / 291 |

Zstandard saved half the storage versus Snappy but took 2.8× as long
with eight workers. It was 29% slower than DuckDB with eight threads.
The 2× time and 512 MiB resident memory goals held in this matrix.
Serial peak uses VmHWM. Tree memory is the largest sampled sum of
parent and child RSS in a separate run. Sampling can miss peaks and
shared pages can count more than once. These are observations, not caps.
The [failed v6 run](results/failed-v6/) stopped at Zstandard because
a large Huffman literal stream overwrote the decoding table. The v7
workspace separates the two and the failing layout is a regression test.

## Reproduction and interpretation

```sh
benchmarks/table.sh             # current regression and damage probes
benchmarks/table.sh parallel    # v3 shard-count matrix
benchmarks/table.sh final       # v5 grouped matrix after the NULL merge fix
benchmarks/table.sh codecs      # v7 eight-file codec matrix
benchmarks/table.sh current     # rerun grouped matrix with the working reader
.venv/bin/python benchmarks/report.py
```

Set up the local tool and test environment per the [project README](../README.md).
Drivers write new runs under .build. The historical table, advanced and
group modes reproduce earlier binaries. Each run logs its executable hash.
Tests use the working reader. The timing drivers also compare the measured
binary with DuckDB on each case. The benchmark runs one warm-up then
reports the median of four timed runs per engine and case for the
three matrices above. Zero timings include program startup and CSV
output. DuckDB uses resident CLI wall timers, with millisecond resolution.
Docker startup, data generation and verification are outside the timers.
The parallel driver also records one advisory cache-eviction trial per
engine, including CLI startup. The OS and VM may retain cached pages.
Timing variability, synthetic distributions and differing execution
models limit the conclusions. No joins or remote reads were measured.

# Configurable integer query

[Driver](query_trials.sh) · [Process timings](results/query/runs.csv) ·
[Resident timings, file metadata and binary hashes](results/query/runs.log)

```sql
SELECT count(*), sum(revenue), count(revenue)
FROM 'wide.parquet' WHERE buyer >= 1000;
```

Median milliseconds over six warm runs after one discarded run, native
Linux ARM64 in Docker. DuckDB 2.0.1 produced and queried both files at
each scale. ZeroLang and the one-thread DuckDB CLI alternate launch order
and include process startup. Resident DuckDB uses its internal wall timer
in separate sessions. Docker startup, fixture creation and validation are
outside the timings. The default session reported 10 threads.

| Rows | Codec | ZeroLang 1 | DuckDB CLI 1 | DuckDB resident 1 | DuckDB resident 10 |
|---:|---|---:|---:|---:|---:|
| 10M | None | 30.75 | 202.03 | 112.00 | 28.50 |
| 10M | Snappy | 107.19 | 337.03 | 252.50 | 38.50 |
| 100M | None | 289.83 | 1204.33 | 1114.50 | 256.00 |
| 100M | Snappy | 1152.90 | 2581.72 | 2870.00 | 476.50 |

The PLAIN file stores revenue (BIGINT, ~20% null), an unused BIGINT and
buyer (INTEGER, ~10% null) in that order. All runs matched across codecs
and engines. At 100M the result was `45004891,3207395713,36004170`.
Snappy reduced total bytes from 1,826,416,007 to 1,134,411,431.
ZeroLang elapsed time rose 3.98×. This measures the complete scan, including
decoding and memory traffic. The unused column also contributes to file size.
The resident 10-thread uncompressed range was 193–521 ms at 100M and
overlapped ZeroLang's 278–341 ms. The Snappy ranges did not overlap.
These warm synthetic measurements cover one predicate and distribution.

From the project root, run `benchmarks/query.sh --benchmark` with Docker,
the local tools in the [setup instructions](../README.md) and several GB
of free Docker storage. New results go under `.build/query-run.*`.
Run `.venv/bin/python benchmarks/query_summary.py` for archived medians
and ranges or pass a run directory as the argument. The driver validates
every answer and the summary checks the run counts.

# INT64 dictionary decoding

The [3,672-byte reader](../engine/orders.hex) accepts PLAIN and
PLAIN_DICTIONARY chunks. The [paired run](dictionary.sh) writes identical
values twice. The control sets DICTIONARY_SIZE_LIMIT to 1. The other file
uses DuckDB defaults. Customer IDs stay PLAIN and amounts cycle through
20,001 distinct values. Neither file uses a compression codec or nulls.
The [differential suite](orders.sh) tests nullable dictionaries separately.

| Rows | Amount encoding | File bytes | ZeroLang ms | DuckDB ms |
|---:|---|---:|---:|---:|
| 10M | PLAIN | 160,022,711 | 18.14 | 145.50 |
| 10M | Dictionary with PLAIN tail | 114,717,589 | 36.72 | 82.50 |
| 100M | PLAIN | 1,600,226,210 | 223.45 | 1,005.00 |
| 100M | Dictionary with PLAIN tail | 1,145,498,866 | 346.04 | 746.50 |

Each median covers six trials after one warm-up, native Linux ARM64 and
one thread. ZeroLang alternated file order and includes process startup.
Resident DuckDB 2.0.1 ran afterward, PLAIN first. No cache flushing.
The 100M ZeroLang ranges were 139–421 ms for PLAIN and 319–358 ms for
dictionary. The latter was slower in five of six pairs. Smaller input did
not guarantee lower elapsed time. The decoder performs dictionary lookups
and writes decoded values to temporary memory before aggregation. A separate
experiment would be needed to isolate those costs.

Both files yielded 50,000,126 matches and a sum of −162,990 at 100M.
DuckDB selected dictionary encoding for 813 of 814 amount chunks. The
last group used PLAIN. Tests also cover both columns encoded, changing
dictionaries, mixed nulls, unequal page boundaries, repeated IDs, and
rejection of malformed cardinalities, widths, runs and out-of-range IDs.
The original 122,880-row rejection fixture returned 121,880 matches and
a sum of −115,241. See [input limits](../README.md).

Run `LAYOUT=dictionary benchmarks/run.sh` to reproduce, or
`python3 benchmarks/dictionary_summary.py` to check the archived
[trials](results/dictionary/runs.csv) and [validation log](results/dictionary/runs.log).
The following sections describe earlier iterations.

# Nullable scan optimization

The [orders reader](../engine/orders.hex) now uses conditional selection
instead of branching on each null or rejected amount. ARM NEON expands eight
packed definition bits into eight validity bytes and counts them together.
The last partial byte uses scalar code. RLE and all-present paths remain
separate. This still materializes validity bytes.

Elapsed medians in ms on native Linux ARM64, one thread. Each file was shared
by the [original](../engine/orders-v1.hex), [scalar](../engine/orders-scalar.hex)
and NEON readers, rotating first position across six timed rounds after a
warm-up. Wins compare NEON against the original in the same round. DuckDB
2.0.1 ran afterward in a resident process. Its timings exclude process
startup, while all ZeroLang timings include it. No cold-cache or parallel
claims follow from this experiment.

| Rows | Nulls | Original | Scalar | NEON | DuckDB | Wins |
|---|---|---:|---:|---:|---:|---:|
| 10M | None | 17.72 | 16.81 | 17.51 | 90.50 | 3/6 |
| 10M | IDs | 35.78 | 30.16 | 20.80 | 96.00 | 6/6 |
| 10M | Amounts | 48.48 | 29.78 | 21.75 | 124.50 | 6/6 |
| 10M | Both | 59.94 | 41.69 | 22.86 | 239.00 | 6/6 |
| 100M | None | 181.72 | 166.39 | 151.39 | 821.50 | 5/6 |
| 100M | IDs | 442.70 | 436.78 | 339.74 | 979.50 | 4/6 |
| 100M | Amounts | 441.03 | 315.16 | 196.29 | 1,097.00 | 6/6 |
| 100M | Both | 623.96 | 426.63 | 242.96 | 1,184.50 | 6/6 |

Each layout uses the same underlying customer IDs and amounts as below.
ID nulls mask roughly 10% and amount nulls roughly 20%. Rates and selectivity
differ, so these layouts cannot isolate column identity alone. The all-present
loop is unchanged. Treat differences there as timing variability. The ID-only
100M results were especially noisy. With both columns nullable, the optimized
reader took 1.60 times as long as its all-present control at 100M rows.

Every reader result matched DuckDB on COUNT(*), SUM(amount) and COUNT(amount).
The timed DuckDB query requests the first two. The [edge cases](results/null_matrix/checks.log)
include independent seeded null patterns, partial bytes, unequal page counts,
checked overflow and qualifying rows with no present amounts.

Reproduce with `LAYOUT=matrix benchmarks/run.sh`. Use
`python3 benchmarks/matrix_summary.py` to check the archived [paired results](results/null_matrix/runs.csv)
and [DuckDB timings, file sizes and null counts](results/null_matrix/runs.log).
Earlier measurements below used the original scalar reader.

# Nullable orders versus the all-present control

Same two-column query, Linux ARM64 orders executable, DuckDB 2.0.1 and
underlying values as below. The nullable run masks customer IDs with
`hash(i,17)%10=0` and amounts with `hash(i,53)%5=0`. The fresh control
ran immediately afterward. Both use uncompressed PLAIN encoding. Each
median is in milliseconds across nine runs following one warm-up. DuckDB
resident timings exclude startup. Standalone timings include it.

| Rows | Variant | ZeroLang 1 thread | DuckDB CLI 1 thread | Resident 1 thread | Resident 10 threads |
|---:|---|---:|---:|---:|---:|
| 10M | All present | 16.28 | 125.25 | 84 | 22 |
| 10M | Nullable | 63.82 | 145.79 | 114 | 24 |
| 100M | All present | 151.08 | 876.92 | 848 | 210 |
| 100M | Nullable | 654.57 | 1,213.37 | 1,178 | 260 |

The 100M nullable file was 13.4% smaller but took ZeroLang 4.33 times as
long. Mixed validity forces the reader to expand definition levels and
advance value pointers conditionally. These runs do not separate those costs
from changes in file size, selectivity, or run order. Parallel DuckDB was
faster on nullable data at both scales.

The 100M file had 9,995,180 missing IDs and 19,998,542 missing amounts.
45,004,891 rows passed, 36,004,170 contributed to SUM, and the sum was
3,207,395,713. Every timed ZeroLang triple matched a separate DuckDB check.
The timed DuckDB query still computes only COUNT(*) and SUM(amount).

Run `LAYOUT=orders_nullable benchmarks/run.sh` and `LAYOUT=orders benchmarks/run.sh`.
Use `python3 benchmarks/summary.py --run orders_nullable` or `--run orders_control`
for the archived [nullable](results/orders_nullable/) and [control](results/orders_control/)
runs. Earlier measurements below are retained separately.

# Two-column filtered aggregate

```sql
SELECT COUNT(*), SUM(amount) FROM 'orders.parquet' WHERE customer_id >= 1000;
```

The [2,552-byte orders executable](../engine/orders.hex) runs single-threaded
on Linux ARM64. DuckDB 2.0.1 wrote uncompressed PLAIN files with 122,880 rows
per full group. About half of the customers match. Timed columns contain no
nulls. Median elapsed milliseconds after one warm-up, nine trials per case.
Both standalone timers include process startup. Resident DuckDB uses its
internal CLI timer. Runs use the same files in Docker on Apple Silicon with
no forced cache flushing. All measured answers matched.

| Rows | ZeroLang | DuckDB CLI 1 thread | Resident 1 thread | Resident 10 threads |
|---|---:|---:|---:|---:|
| 10,000,000 | 16.23 | 121.75 | 82 | 20 |
| 100,000,000 | 184.15 | 1,363.57 | 1,116 | 218 |

The 100M-row result was 50,000,126 matches and a sum of 72,286,516.
The ZeroLang range of 156–953 ms overlaps parallel DuckDB's 159–377 ms.
The median gap does not establish a reliable parallel advantage.

## Implementation and validation findings

- The 100,003-row fixture used a 64 KiB page size limit. Independent null
  patterns produced 12 customer pages and 7 amount pages. The logical-row
  selection yielded 90,002 matches and 45,000 present amounts, summing to
  2,217,015,000. Matching pages by ordinal would lose alignment.
- All 2,001 rows matched in the all-null amount test. A separate non-null
  count distinguishes SQL NULL from a real zero sum.
- DuckDB selected PLAIN_DICTIONARY for 20,001 repeated amounts despite
  compression being disabled. The rejection test preserves that case.
  Timed data uses higher cardinality. Dictionary decoding remains future work.
- Pages with a single all-present run skip validity expansion. The earlier
  [exploratory run](results/orders_initial/) used a different DuckDB projection
  with an extra count. It is excluded from the reported medians and cannot
  isolate the effect of the fast path.

Run `LAYOUT=orders benchmarks/run.sh` to execute [checks and timings](orders.sh).
Run `python3 benchmarks/summary.py --run orders` to summarize [raw runs](results/orders/).
See the [input restrictions](../README.md).

# Footer-based scan versus DuckDB 2.0.1

The [1,984-byte reader](../engine/scan.hex) computes a fixed count and sum
for nonnegative values. Both engines read the same single-column uncompressed
Parquet file inside Linux ARM64 on Apple Silicon. Median warm-cache wall
times in milliseconds, one warm-up and nine measured trials per configuration.
ZeroLang is single-threaded. Both standalone columns include process startup.
Resident DuckDB runs use its CLI timer after startup.

| Layout | Rows | ZeroLang | DuckDB CLI 1 thread | Resident 1 thread | Resident 10 threads |
|---|---:|---:|---:|---:|---:|
| Mixed | 10,076,160 | 10.22 | 78.42 | 47 | 12 |
| Mixed | 100,638,720 | 92.81 | 554.45 | 460 | 94 |
| Sorted | 10,076,160 | 1.49 | 42.71 | 9 | 5 |
| Sorted | 100,638,720 | 8.94 | 87.99 | 58 | 19 |

Every count and sum matched. Mixed data has roughly half the values qualifying
and requires scanning all groups. The 100M mixed ranges overlap substantially
(88.86–260.75 ms for ZeroLang and 86–127 ms for parallel DuckDB).
Sorted data has 10% qualifying. At 100M rows, 737 of 819 groups have strictly
negative maxima, leaving 82 groups to scan. Ordering and selectivity both
change between layouts. This comparison does not isolate the gain from pruning.

The [tests](check.sh) check a relocated chunk, malformed metadata and a
damaged page in a negative-only group. Corrupting that page leaves the answer
intact. Corrupting the group whose maximum is zero causes rejection, confirming
the boundary group is actually read. The [input contract](../README.md)
describes the supported footer fields and the trust placed in writer statistics.

Run `benchmarks/run.sh` for mixed data or `LAYOUT=sorted benchmarks/run.sh`
for sorted data. Summarize the archived [mixed](results/footer/) and
[sorted](results/sorted/) runs with `python3 benchmarks/summary.py` and
`python3 benchmarks/summary.py --run sorted`. The sections below preserve
the earlier benchmarks.

## Earlier variable-page reader versus DuckDB 2.0.1

Same deterministic data and COUNT/SUM query as the original benchmark below.
One warm-up and nine timed runs per configuration. Median wall time in ms.

| Rows | ZeroLang 1 thread | DuckDB CLI 1 thread | DuckDB resident 1 thread | DuckDB resident 10 threads |
|---:|---:|---:|---:|---:|
| 10,076,160 | 9.83 | 87.17 | 45 | 14 |
| 100,638,720 | 95.91 | 587.56 | 518 | 119 |

All answers matched. The 100M-row ZeroLang range was 89.68–292.47 ms.
Parallel DuckDB ranged from 94 to 765 ms. With this variability the small
median gap does not establish a consistent advantage over parallel DuckDB.
The original and updated ZeroLang medians are within 1 ms on both sizes.

The [1,112-byte engine](../engine/dynamic-baseline.hex) reads varying page sizes and
definition levels. Timings are for the original all-present files. Separate
[correctness checks](check.sh) cover nulls, uneven groups, tiny and empty
files, corrupt input and overflow. See the [input contract](../README.md).
Run `python3 benchmarks/summary.py --run dynamic` to summarize [these runs](results/dynamic/).
The [original executable source](../engine/fixed-baseline.hex)
is retained for comparison. The fixed-layout description below is historical.

## Original fixed-layout benchmark

Query: `SELECT count(*), sum(n) FROM read_parquet('data.parquet') WHERE n >= 0`.

Median wall time on Apple Silicon in Docker Linux ARM64, warm filesystem cache.
DuckDB [2.0.1](https://github.com/duckdb/duckdb/releases/tag/v2.0.1), build 8d78114e90.
Both engines read the same local file inside the container. No emulation.

| Rows | ZeroLang 1 thread | DuckDB CLI 1 thread | DuckDB resident 1 thread | DuckDB resident 10 threads |
|---:|---:|---:|---:|---:|
| 10,076,160 | 9.61 ms | 78.40 ms | 46 ms | 15 ms |
| 100,638,720 | 96.11 ms | 487.92 ms | 485 ms | 106 ms |

Every result matched. The larger file yielded 50,319,489 matches and a sum
of 12,579,919,497,953. The 100M ZeroLang times spanned 83.92–241.52 ms,
overlapping the parallel DuckDB range of 95–129 ms. Treat the parallel
comparison as close on this machine. No cold-cache or peak RSS measurement.

### What the original benchmark measures

The 456-byte hand-authored ELF uses lseek and mmap on a seekable stdin file,
checks both PAR1 markers and footer length, validates a fixed 31-byte page
prefix, and fuses signed comparison, count and checked sum in one loop.
It writes two little-endian 64-bit words. Interpret zero matches as a null
sum. An unsupported page prefix, invalid bounds, sum overflow or I/O failure
exits with status 2. The executable is packed with zero and tested natively.
It has no dependency on DuckDB, a compiler or a language runtime. It has
not been formally verified as a whole executable.

**Only use the benchmark fixtures.** Each row group has one 122,880-row
uncompressed PLAIN INT64 page, one all-present definition run and no nulls.
The query and layout are hard-coded. There is no schema or Thrift parser.
Other files could be misinterpreted even if their page prefix matches.
DuckDB performs general SQL planning and metadata handling. The timing
advantage measures specialization on this layout and cannot be extrapolated
to general Parquet queries.

### Reproduce

Run `benchmarks/run.sh >.build/new.csv 2>.build/new.log` after creating
`.build`. Requires ZeroLang, gh and Docker with a native ARM64 Linux VM.
The Rust image supplies Bash and utilities only. No Rust code is built or run.
DuckDB generates deterministic values with approximately 50% selectivity.
File creation, container startup and output validation are outside timers.

Standalone measurements include process startup and output. Engine order
alternates. Two passes each discard run 0 and retain 9 runs per size.
The second pass adds persistent DuckDB CLI .timer measurements with one
warm-up and 9 retained runs per size and thread setting. Resident tests
run after standalone tests. The CLI reports to millisecond precision.
See [raw runs](results/) and run `python3 benchmarks/summary.py --baseline` for the
archived summary. The script also tests a single page and rejection of empty,
truncated and corrupted input.
