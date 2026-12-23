# Single-table checkpoint before joins

[Reader v14](../../../engine/table-v14.hex) · [Checks](checks.log) · [Linux SQL and binary hashes](final.log) · [Native workload definitions](../../mac_cases.py)

## Results and decisions

Keep the all-present grouped comparison loop. The old loop bounced between
the generic predicate, hash lookup and output paths for every row. V14
compares in place and loads the first bucket's key and occupancy together.
A rejected row writes a zero reference. Insertion and collision still use
the checked probe. Nullable and compound filters retain the general path.
The [loop-only trial](paired.csv) won every serial and parallel taxi
grouping round on both range and equality predicates. The [final Linux
trial](final.csv) reproduced all 28 wins. Dense FHV grouping and ordinary
taxi scans showed no convincing improvement.

Use the optional caret mode for a few disproportionately large files.
Each worker walks the same ordered list and claims a global row-group
ordinal from the isolated queue. All workers still validate metadata.
This costs repeated footer work, so whole-file claims remain the default
for lists. On 59,986,052 skewed lineitem rows, grouping went from 514 to
203 ms. The paired speedup was 2.53× over v13 and 1.26× over DuckDB.
The scan went from 345 to 179 ms. These are separate comparisons.

## Inputs and timing

The [generator](../../lineitem.py) uses DuckDB 2.0.1 dbgen in ten steps.
SF1 has 6,001,215 rows. SF10 has 59,986,052. Each generated projection
has quantity as INT32, extended price in cents as INT64 and discount in
integer percentage points as INT32. Both layouts partition the same rows
into 12 Snappy shards, with either equal weights or a 45% first shard
followed by eleven 5% shards. [The inventory](lineitem.log) records row
counts, file sizes and SHA-256. These are custom filtered aggregates on
generated data, outside the official TPC-H query suite.

The ungrouped query selects quantity below 25 and sums cents. The grouped
query selects discount at least 3 and groups by discount. See the [SQL](final.log)
for every aggregate. The remaining workloads use original NYC TLC and
ClickBench files. Only serialtaxi and serialeq use one worker on Linux.
The Linux CLI comparison runs in the same ARM64 Docker VM, using a fresh
reader and resident DuckDB 2.0.1. Each query has a warm-up and seven
alternating measured rounds with byte-for-byte comparisons after every
execution. Linux ratios are medians of paired ratios. Native tables show
ratios of medians, with an explicit worker count. The Mac host pre-maps
inputs for ZeroLang. [Timing boundaries and safety](../native/README.md)
apply here too. No worker was pinned.

## Compatibility

The Apache [snapshot](apache-revision.txt) contains 87 files under data
and 23 under bad_data ending in .parquet. [Before](apache.tsv) and
[after](final.tsv) inventories include hashes and classifications.
For the regular files the driver asks DuckDB for a simple signed integer
column and compares COUNT(*), SUM and COUNT(column) under IS NOT NULL.
For files without a usable oracle it only probes rejection with a default
name. Bad data goes only to the reader in a network-disabled, read-only
container with resource limits and a timeout.

V14 matched 4 of 37 comparable integer cases, up from 2. It rejected the
other 33, all 47 without a suitable integer column, 3 oracle errors and
all 23 malformed fixtures. No wrong answers, crashes or timeouts were
observed. This demonstrates limited interoperability. The corpus includes
nested schemas, unsupported compression, CRC-bearing pages and deliberately
invalid layouts. Rejection alone does not establish which feature stopped
a given file, or prove that every malformed file is safe.

Both Apache empty-page fixtures now return 3,6,3. The reader skips
zero-value data pages with zero stored and decoded lengths. The V2 required
path also needed to set the physical value count without overwriting
footer state. The [fixture suite](../../../tests/table_fixtures.py) adds
field IDs, per-chunk key/value lists, missing statistics, tied bounds,
required fields, duplicates across files and late schema drift. Other
optional metadata orders remain outside the tested set.

## What changed under the profiler

The [v13](v13.log) and [v14](v14.log) serial samples use five runs per
workload and compare each sampled result to its uninstrumented counterpart.
The fraction attributed to predicate instructions dropped from 24.9% to
8.1% for taxi and from 25.7% to 8.4% on ClickBench. Combining predicate
and key lookup avoids overinterpreting how the new loop is divided into
stages. That combined share went from 42.3% to 26.7% on taxi. Samples
are approximate, and CPU shares do not predict wall time directly.

The separate [memory pass](memory.csv) compares v13 with both experimental
dictionary lookups. Taxi had about 1,130 minor faults, 156 major faults
and 16 MiB peak anonymous memory in each variant. All three reused the
same scratch space. On an eligible page of N rows and D dictionary
entries the direct path replaces 8N bytes of expanded values with D bytes
of predicate results. Both paths write N selection bytes. This counts
logical stores, not physical memory traffic. The sampled fault counts
and footprint provide little evidence that faults explain the timing
difference. Keep the lookup experiments disabled.

## Reproduction

Prepare the public files and Linux DuckDB CLI with the public suite.
Check out apache/parquet-testing at the recorded revision in
`.build/parquet-testing`. Put the signed DuckDB 2.0.1 tpch extension
for the local Python platform in `.build/tpch.duckdb_extension`.
Run `.venv/bin/python benchmarks/lineitem.py` to create both scales.
Run `benchmarks/prejoin.sh` and then `benchmarks/native.sh full v14`
separately. The scripts write to fresh directories. The layout gate
checks the new hash index, reference stores, miss paths and zero-length
page guards as well as the [existing memory checks](layout.log).

## Linux v14 against v13 and DuckDB

[Raw timings](final.csv). V14 uses shared row groups for the four
skewed cases. The other cases keep the same scheduling policy as v13.
| Case | v13 ms | Candidate ms | DuckDB ms | v13 / candidate | DuckDB / candidate | Wins vs v13 |
|---|---:|---:|---:|---:|---:|---:|
| serialtaxi | 385.85 | 309.45 | 413.00 | 1.27× | 1.35× | 7/7 |
| serialeq | 333.88 | 246.39 | 291.00 | 1.36× | 1.17× | 7/7 |
| taxi | 76.25 | 60.74 | 71.00 | 1.23× | 1.14× | 7/7 |
| sparse | 65.63 | 52.15 | 52.00 | 1.26× | 1.02× | 7/7 |
| dense | 24.86 | 25.10 | 40.00 | 0.99× | 1.62× | 1/7 |
| hits | 17.55 | 15.50 | 30.00 | 1.12× | 1.94× | 7/7 |
| click | 178.18 | 156.91 | 250.00 | 1.15× | 1.57× | 6/7 |
| scan | 53.60 | 54.61 | 56.00 | 1.00× | 1.03× | 3/7 |
| sf1-balanced | 24.35 | 21.50 | 35.00 | 1.04× | 1.71× | 4/7 |
| sf1-balanced-group | 29.84 | 29.91 | 48.00 | 1.09× | 1.60× | 4/7 |
| sf1-skew | 38.39 | 33.04 | 34.00 | 1.18× | 1.04× | 6/7 |
| sf1-skew-group | 60.91 | 42.27 | 37.00 | 1.33× | 0.99× | 6/7 |
| sf10-balanced | 170.26 | 169.22 | 228.00 | 1.02× | 1.34× | 4/7 |
| sf10-balanced-group | 219.06 | 207.68 | 240.00 | 1.06× | 1.15× | 5/7 |
| sf10-skew | 345.01 | 179.27 | 263.00 | 1.92× | 1.43× | 7/7 |
| sf10-skew-group | 514.04 | 202.55 | 257.00 | 2.53× | 1.26× | 7/7 |

## Same binary, different schedules

[Identical hashes](claims.log) · [Raw timings](claims.csv)

Both columns run v14. The candidate uses shared row groups. With skew,
it won all 14 rounds and cut grouped time from 521 to 218 ms. On balanced
shards it lost all seven scans and five grouped rounds. Keep the choice
explicit until the cost of estimating imbalance is measured.

| Case | files ms | Candidate ms | DuckDB ms | files / candidate | DuckDB / candidate | Wins vs files |
|---|---:|---:|---:|---:|---:|---:|
| claims-balanced | 159.35 | 191.98 | 253.00 | 0.87× | 1.26× | 0/7 |
| claims-balanced-group | 205.94 | 214.84 | 247.00 | 0.98× | 1.15× | 2/7 |
| claims-skew | 358.02 | 178.43 | 241.00 | 2.02× | 1.34× | 7/7 |
| claims-skew-group | 520.64 | 217.93 | 294.00 | 2.38× | 1.35× | 7/7 |

## Native Apple Silicon

[Raw timings](native.csv) · [SQL, digests and image hashes](native.log)

Eight-worker full ClickBench grouping fell from 142 to 108 ms. Taxi
grouping improved from 72 to 56 ms but DuckDB took 47 ms. Some ungrouped
controls slowed, particularly the eight-worker NULL case. The two native
2× wins still hold on the serial NULL filter and parallel one-file scan.
The Mac comparison used the ordinary scheduler throughout.

| Query | v13 ms | v14 ms | DuckDB ms | DuckDB / v14 | v14 wins vs v13 |
|---|---:|---:|---:|---:|---:|
| hits 1 | 32.67 | 33.52 | 46.45 | 1.39× | 1/7 |
| hits 8 | 7.85 | 8.02 | 10.41 | 1.30× | 3/7 |
| hitsgroup 1 | 77.28 | 60.77 | 81.01 | 1.33× | 7/7 |
| hitsgroup 8 | 14.74 | 12.82 | 17.05 | 1.33× | 7/7 |
| taxi 1 | 157.89 | 159.41 | 229.83 | 1.44× | 1/7 |
| taxi 8 | 31.77 | 32.09 | 38.32 | 1.19× | 2/7 |
| taxigroup 1 | 363.65 | 285.76 | 288.27 | 1.01× | 7/7 |
| taxigroup 8 | 71.94 | 56.15 | 47.25 | 0.84× | 6/7 |
| null 1 | 53.62 | 54.46 | 135.89 | 2.50× | 3/7 |
| null 8 | 16.69 | 19.47 | 31.02 | 1.59× | 2/7 |
| dense 1 | 90.93 | 90.30 | 124.01 | 1.37× | 3/7 |
| dense 8 | 19.59 | 19.93 | 23.68 | 1.19× | 1/7 |
| one 1 | 79.41 | 79.30 | 146.20 | 1.84× | 5/7 |
| one 8 | 12.89 | 12.81 | 28.03 | 2.19× | 4/7 |
| zoneeq 1 | 191.54 | 190.26 | 181.71 | 0.96× | 3/7 |
| zoneeq 8 | 36.73 | 36.72 | 32.55 | 0.89× | 4/7 |
| width 1 | 32.47 | 32.72 | 49.23 | 1.50× | 0/7 |
| width 8 | 8.02 | 8.43 | 10.62 | 1.26× | 2/7 |
| click 1 | 433.68 | 430.66 | 582.06 | 1.35× | 7/7 |
| click 8 | 64.83 | 66.47 | 98.81 | 1.49× | 1/7 |
| clickgroup 1 | 946.99 | 750.84 | 951.89 | 1.27× | 7/7 |
| clickgroup 8 | 142.48 | 108.45 | 149.07 | 1.37× | 6/7 |
