# Floating-point filters and large byte groups

[Plan](../../../PLAN.md) · [Syntax](../../../README.md#floating-point-filters) · [Memory layout](../../../engine/MEMORY.md#independent-columns) · [Paired timings](tables.md) · [Worker profile](profile.md)

## Filtered taxi aggregates

The [original files](projection.log) contain 26,388,179 yellow taxi trips
from January through August 2024. The [binary32 control](../../numeric_data.py)
rewrites four columns with Snappy, converting distance and fare to FLOAT
and keeping the tip as DOUBLE. Compare engines within each layout. The
projection changes encoding, width and row-group boundaries.

All four [queries](../../numeric_trials.sh) select trips of at least 5.25
miles. Distance aggregates fare. Range also requires fare below 30.75 and
aggregates tip. Same aggregates distance. Zone aggregates fare by pickup
zone. Each returns row count, sum, defined count, extrema and mean. The
[checker](../../double_check.awk) requires exact keys, counts, NULLs and
parsed extrema. Finite sums and means have tolerance
`1e-10 * (1 + abs(reference))`. DuckDB widens FLOAT extrema before printing
to preserve the full binary32 value when reparsed as binary64.

The [first implementation](numeric.csv) used sortable signed words for
all comparisons. The [controlled fusion trial](fused.csv) rotates the
[unfused reader](../../../experiments/numeric-unfused.hex), the
[fused reader](../../../experiments/numeric-fused.hex) and DuckDB.
For a single comparison on the measure itself, the reader now accumulates
matching values during the first decode. Serial DOUBLE fell from 259.01
to 131.29 ms, a paired 1.98× improvement over the old loop and 1.53× over
DuckDB. Serial FLOAT improved 1.85× and 1.56× respectively. The other
shapes can skip sortable-word conversion on fully defined primary pages.
The fused build beat DuckDB in all 16 cases by 1.12–1.75×.

The [final reader](release.csv) includes the new byte slots. A separate
rerun against DuckDB gave paired speedups of 1.10–1.57×. Standalone
latency medians favored the reader in 15 of 16 cases. On eight-worker
yellow distance the reader won four of seven pairs but its median was
112.88 ms against 98.86 ms. That case remains inconclusive. No case
cleared the 2× goal against DuckDB.

## Where Q14 spends time

The [profile](profile.md) covers two separate instrumented runs on
99,997,497 rows. The sampler adds a worker timer to [v26](../../../engine/table-v26.hex).
[The report](../../pressure_report.py) checks that the original instruction
stream differs only at the hook. Of 24,745 worker samples, byte probing
and equality took 26.2%, byte hashing 2.7%, pair allocation and publication
16.6%, pair lookup 12.1%, and Snappy 11.0%. The sampled PC may be adjacent
to the instruction responsible. Parent ranking is outside these samples.

The [pressure control](pressure.csv) alternated fresh processes over one
warmup and five measured rounds with a 5 GiB cgroup, swap disabled and
a 1,500 MB DuckDB limit. Median v26 and DuckDB latencies were 3,163 and
2,633 ms. The reader incurred more faults, including 883 vs 289 median
major faults. Both varied widely. We saw zero cgroup file refaults, memory
stall microseconds and limit or OOM events. The shared cgroup peak was
2,765,357,056 bytes. These measurements cannot explain host or VM stalls.
Use the paired trials below for the optimization decision.

## Key length tags and composite frequency counts

The [size query](../../composite_size.sql) found [13,172,392 rows](size.csv)
with a nonempty phrase, 6,019,102 phrases and 10,681,408 phrase/user
pairs. The largest phrase had 23,673 distinct users. No single phrase
approaches the pair limit here. For Q15, 92 engine IDs produced 6,474,212
engine/phrase pairs. Their records require at least 207,174,784 bytes
in addition to the phrase records, slot arrays and reservation overhead.

The [promoted reader](../../../experiments/byte-length.hex) stores the
length beside the record offset in each existing eight-byte slot.
A wrong length avoids fetching a record. A possible match still requires
full equality. The control is the fused build above.

| Eight workers | Tagged ms | Control ms | DuckDB ms | Control / tagged | DuckDB / tagged |
|---|---:|---:|---:|---:|---:|
| [Q14, 100 shards](tag100.csv) | 1,640 | 2,012 | 1,267 | 1.15× | 0.76× |
| [Q15, 100 shards](tag-pairs.csv) | 1,688 | 2,533 | 1,325 | 1.56× | 0.82× |
| [Q34, eight shards](tag-url.csv) | 470 | 524 | 410 | 1.12× | 0.77× |

Keep the tag for large groups. It is a trade-off. [Small Q11 and Q14](tag-small.csv)
improved only 2% and eight-shard Q15 regressed by about 2% in parallel
and 9% serially. DuckDB still wins these grouping comparisons. The
[initial Q15 run](composite.csv) used a different session and should
not be used as a before/after comparison. Q15 supports one byte key and
one nullable signed integer with a frequency limit of 1–64. It has no
general tuple aggregation or automatic spill.

## Q34 and the cost of rescanning

[URL sizing](url-size.csv) found no NULL URLs at either scale, so the
empty-prefix filter covers every row. Eight shards require at least
416,929,048 bytes for 2,266,417 records. The 100-shard input needs
4,612,142,056 bytes for 18,342,019 records. The hottest URL occurs
3,288,173 times. A tiny result limit does not cut this state requirement.

The 892 MiB record arena requires at least five perfectly balanced
partitions before padding and abandoned reservations. Eight is the
first supported count that can work. The [full capacity check](url-full.csv)
returned the same ten keys and counts in descending count order with
[identical output hashes](url-full.log). Eight scans took 60.76 s.
DuckDB took 26.55 s with a 2,300 MB limit and up to 12 GB of temporary
space. Each ran once, DuckDB first. Treat this as evidence of feasibility.
A partitioned single decode deserves a controlled trial before further
hash tuning. ZeroLang currently writes no scratch files.

## Validation and reproduction

The [release checks](validation.log) cover 396 floating-point cases
including 95 binary64 round trips, 168 stdin cases, 2,622 table cases,
nine SQL cases and 612 damage probes. The [initial failures](base-tests.log)
came from four stale rejection expectations for a now-supported DOUBLE
filter. The older stdin reader retains those rejections. The [Apache
report](apache.tsv) matches the previous 110-file report byte for byte.
It tests selected integer projections and rejection behavior. The
[known DuckDB pushdown discrepancy](../../../BUGS.md) still has a separate
reproducer. Use trusted input files only.

Run from the project root with the existing ZeroLang tool, Python
environment, Docker Linux ARM64 image, DuckDB CLI 2.0.1 (8d78114e90)
in `.build/duckdb`, January–August yellow taxi files in `.build/real/yellow`
and ClickBench shards 0–99 in `.build/real/hits`. The Apache check uses
the [pinned snapshot](../../../BUGS.md) in `.build/parquet-testing`. Allow space for the
derived taxi files and temporary DuckDB data. Query numbering follows the
[ClickBench DuckDB workload](https://github.com/ClickHouse/ClickBench/blob/main/duckdb/queries.sql).

```sh
bash benchmarks/table.sh
bash benchmarks/numeric.sh all
```

The [driver](../../numeric.sh) accepts `numeric`, `profile`, `keys`, `urls`
and `apache` separately. Standard [trials](../../join_trials.sh) rotate a fresh
reader and resident DuckDB session, plus a control where shown. Each
writes the answer before timing stops. Result checks run afterward.
Use one warmup and seven measured rounds with one or eight workers.
The container limit is 3 GiB for taxi and 5 GiB for ClickBench.
Latencies are medians. Ratios are medians of paired times, which can
differ from ratios of medians. The raw CSV label `join` denotes the
candidate reader. All queries here read a single logical table.
