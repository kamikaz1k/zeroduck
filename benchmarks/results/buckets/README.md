# Exact adaptive top-K and compound range pruning

[Plan](../../../PLAN.md) · [CLI](../../../README.md#adaptive-top-k-byte-counts) · [Memory and proof](../../../engine/MEMORY.md#adaptive-frequency-ranking) · [Timings](tables.md) · [Final validation](final.log)

## Q34 across 100 shards

The previous reader needed eight scans to count 18,342,019 unique URLs
over 99,997,497 rows. Its [one capacity run](../numeric/url-full.csv)
took 60.76 s. The [new mode](../../../README.md#adaptive-top-k-byte-counts)
found the same ten winners in two scans without writing any partitions.
Use `*a` for this workload. Use `*` for a single scan when memory permits.

In the first two [paired trials](tables.md), ZeroLang reached 2.26×
and 2.35× DuckDB 2.0.1 at 2,300 and 3,500 MB DuckDB limits. These
trials used [the adaptive reader](../../../experiments/bucket.hex)
before the independent narrow-type and statistics changes. The
[final run](final-full.csv) repeats the higher limit on the release
reader. It measured 9.055 s against 24.880 s, with a median paired
speedup of 2.43×. The individual ratios ranged from 1.91× to 5.96×.
Both engines ran as fresh Linux ARM64 processes with eight
workers, alternating order, one warmup and three measured rounds per
session. The timings include opening files and writing the answer.
We compared all ten keys and counts outside the timer and verified
descending counts. [Full](full.log), [higher](higher.log) and
[final](final-full.log) logs include binary and output hashes.

Both processes ran under the same 5 GiB cgroup limit with swap disabled.
DuckDB could use 12 GB of temporary space. The cgroup reached its limit
and recorded reclaim events. The peak column covers the whole container,
including file cache and previous queries. It cannot attribute memory
to either engine. With only three measured pairs and considerable
variation, the result is specific to these files and memory conditions.

## Why two scans work

The [eight-shard cost control](cost.csv) holds the input constant and
changes the number of passes. After warmup, median times were 109 ms
for an empty-prefix count, 599 ms for one exact grouping pass, 572 ms
for two, 898 ms for four and 2,020 ms for eight. A count lacks the
grouping and ownership work, so its latency is only a scan reference.
The apparent one-versus-two difference is small relative to variation.

On all shards, [stream sizing](cost.log) measured 9,038,838,007 bytes of
URL payload. Writing every occurrence once with a four-byte length
would require 9,438,827,995 bytes before rereading. Including a 64-bit
hash, 64-bit count and alignment would require 11,392,364,296 bytes.
DuckDB's hash divided the length-prefixed stream into 1.11–1.33 GB
partitions. This is a skew estimate for a proposed design. No spill
implementation was timed.

Instead, a 32 MiB counter array bounds the count of every key, including
keys that collide. The first scan sets the threshold to the number of
selected rows divided by 65,536, rounded down. At most 65,535 buckets
can exceed it. The second scan compares every byte of the surviving
keys. If the Kth exact count reaches the threshold, an excluded key
could at worst tie. The order of ties is unspecified. Zero threshold
means every observed key was eligible. The bound controls the number
of buckets, while the byte arena limits records.

[Untimed pass diagnostics](audit.csv) showed a cutoff of 1,525 and
4,814,920 reserved record bytes in the second scan. This excludes slot
pages, the histogram, worker scratch, mapped files and process overhead.
The first scan reserved no key records. No fallback ran on the full URL
query. A separate [hook check](../../../tests/check_buckets.py) limits
the diagnostic build to one redirect and the appended stderr report.

If a candidate list fails the proof or exceeds capacity, the outer
process retries all eight ordinary partitions. This can take ten scans.
The [collision fixtures](../../../tests/column_filters.py) include two
one-byte keys in one bucket. At threshold three, a winner tied the
threshold and was certified. At four, the apparent winner had count
three and a skipped key had four. The retry found the true winner.
In the [capacity fixture](capacity.csv), 50,000 long keys overfilled
the single arena at threshold zero. The failed attempt emitted no
winners and all eight regular partitions fit. A regular partition can
still fail if the input is too large or too skewed.

## Smaller controls

[Eight-shard trials](small.csv) used the same adaptive mode on URL,
Title, Referer and nonempty SearchPhrase. Compared with v27 single-pass
grouping, paired improvements were 1.46×, 1.06×, 1.31× and 1.07×.
DuckDB won all four. These controls used the [narrow integer build](../../../experiments/narrow.hex)
before the pruning change. Avoid a global automatic switch.

## Page-view workload

The [ClickBench DuckDB queries](https://github.com/ClickHouse/ClickBench/blob/main/duckdb/queries.sql)
use dates in Q37 and Q38. In these [original Parquet files](metadata.csv),
EventDate is INT32 with a UINT16 annotation and stores days since 1970.
The reader now also accepts UINT8 and INT8. All three ranges fit the
existing signed INT32 decoder. Wider unsigned types remain excluded.

Only four of 325 row groups can contain counter 62 by metadata. They
cover 1,406,798 rows. All 738,172 rows for that counter fall on day
15,901. July alone and that single day consequently test the same
result. A different day matches zero. The wider control selects counters
in [17,1000) and days in [15890,15904), yielding 1,591,782 rows. Six
groups survive the counter bounds. This exposed a performance gap
hidden by the equality queries.

The [initial comparison](dates.csv) took 116.09 ms against DuckDB's
47.18 ms on that wider filter. The old pruning code required one
comparison on the primary column. [The new reader](prune.csv) folds
possible comparisons for up to 16 terms on each column and permits
either side of an AND to eliminate a group. Cross-column OR, missing
statistics and unsupported types retain the scan. On the same wide
query the three-way rerun measured 19.22 ms against 100.26 ms for the
control and 43.13 ms for DuckDB, or 5.22× and 2.08× on paired times.

These are two-column COUNT queries. The full page-view reports require
five predicate columns, including the nonempty grouping key. The
[DuckDB baseline](pageviews.log) found 671,519 rows after both flags,
671,505 nonempty URLs with 298,787 groups, and 660,343 nonempty titles
with 42,155 groups. [Fresh-process DuckDB medians](pageviews.csv) were
195 ms and 304 ms. The general grouping path caps non-NULL groups at
131,072. Addressing the extra filters alone would still leave Q37 over
capacity. The next step is to apply a selection mask to shared byte
counts and add more conjunctive predicates. OFFSET first appears in Q39.

The smaller controls and [date matrix](prune.log) rotate a fresh reader,
a control and resident DuckDB, one warmup and seven measured rounds.
All return complete CSV before timing stops. Reported ratios are medians
of per-round ratios. They can differ from ratios of median times.
The raw label `join` denotes the candidate on one logical table.

## Reproduction

Use the existing Linux ARM64 DuckDB CLI 2.0.1, ZeroLang packer, Python
environment, Docker image and pinned Apache fixtures. Place the 100
original ClickBench shards at `.build/real/hits/0.parquet` through
`99.parquet`. The [driver](../../buckets.sh) runs isolated readers with
read-only inputs, disabled networking and disposable scratch volumes.

```sh
bash benchmarks/buckets.sh all
```

Use `checks`, `cost`, `small`, `full` or `pageviews` for a subset.
The [release log](final.log) covers 2,774 table checks, 168 stdin
checks, nine SQL checks, 396 floating-point checks, packed layout
assertions and 612 damage probes. The [Apache matrix](apache.tsv)
matches the previous 110-file report, including 23 malformed files
rejected. These checks do not establish safety on hostile input.
