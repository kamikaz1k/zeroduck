# ClickBench Q37 and Q38 on the original Parquet shards

[Query examples](../../../README.md#clickbench-page-views) · [Plan](../../../PLAN.md) · [Memory layout](../../../engine/MEMORY.md#predicate-chains) · [Test log](validation.log)

Both reports matched DuckDB 2.0.1 on 99,997,497 rows across the 100 original
ClickBench shards. The [query driver](../../predicate_trials.sh) uses the
[ClickBench DuckDB query definitions](https://github.com/ClickHouse/ClickBench/blob/main/duckdb/queries.sql)
with the dataset's UINT16 day numbers. It applies counter 62, July 2013
(days 15887 through 15917), both zero-valued flags and the nonempty
URL or Title predicate. The reader performs selection, grouping, ranking
and LIMIT directly. The oracle hex-encodes keys after LIMIT to compare
lossless CSV with the positional reader.

| Report | Matching rows | Groups | Top count | ZeroLang ms | DuckDB ms | Paired DuckDB / ZeroLang |
|---|---:|---:|---:|---:|---:|---:|
| Q37 URL | 671,505 | 298,787 | 102,341 | 146.45 | 118.29 | 0.85× |
| Q38 Title | 660,343 | 42,155 | 122,407 | 72.02 | 64.86 | 0.88× |

[Every group](groups.csv) was compared byte for byte after sorting both
full outputs. The [top ten](top.txt) separately passed descending rank,
complete membership and the [previously captured hashes](../buckets/pageviews.log).
Each timed answer was checked against DuckDB. The documented launcher commands
also matched the stored answers. In a separate LIMIT 11 check, ranks
ten and eleven were 3,021 and 2,620 for URL, 10,157 and 8,967 for Title.

## Method and variability

The [runner](../../predicates.sh) uses a network-disabled Linux ARM64
container with read-only inputs, 5 GiB memory, swap disabled, and a
disposable scratch volume. Each engine may use eight workers. The harness
alternates fresh reader processes and queries in a resident DuckDB CLI.
Timing includes file opening, execution and writing the result inside the
container. Packing, Docker launch and comparison are outside the timer.
The CSV label `join` means the reader in the shared timing harness. These
queries read a single sharded table.

Each [first](release.csv), [second](repeat.csv) and [third](third.csv)
session discarded one warmup per engine and retained all seven pairs.
The [summary](../../predicate_summary.py) pools 21 pairs per report.
Latencies are independent medians. The last column is the median of the
21 within-round ratios, so it can differ from the ratio of medians.
The first Q38 session was particularly noisy. Its medians were 182.59
and 101.92 ms, compared with 64.17 and 58.05 ms in the second session
and 66.08 and 62.24 ms in the third. DuckDB led both reports in all
three sessions. The evidence does not support a 2× win.

## What changed

- [Predicate counts](chain.csv) worked before grouping. Each archived
  clause uses a 400-byte record. Both AND and OR update one shared row
  mask in query order. Each referenced column can have its own page
  boundaries. A pure conjunction permits independent min/max rejection.
- [The first grouped reader](unfused.csv) could handle all 298,787 URLs
  by sharing exact byte frequencies across workers. The previous general
  table held 131,072 distinct non-NULL keys. The first version still
  decoded the key twice.
- [Fusing the final byte AND](fused.csv) removed the duplicate decode.
  Within the same session it improved Q37 by 1.30× and Q38 by 1.33×
  over the two-pass reader. The control and candidate ran alongside
  DuckDB in a rotating order.
- [Checking the mask before hashing](mask.csv) gave another 1.28×
  and 1.34× paired improvement against the fused reader with statistics
  enabled. This shortcut is valid on fully defined PLAIN pages. On
  nullable pages, logical rows and physical values can differ. A single
  dictionary entry can also serve selected and rejected rows. Both
  layouts keep the general row-aware counting path.
- [Release count-only controls](counts.csv) took 52.46 vs 86.56 ms
  for Q37 and 44.31 vs 52.22 ms for Q38. These seven-pair controls
  favored the reader by 1.64× and 1.20×. Grouping reverses the result.
  The gap suggests profiling lookup and allocation with different
  cardinalities before tuning the Boolean evaluation loop. Subtracting
  separate timings would not isolate the cost of aggregation.
- [Two-filter controls](control.csv) kept the older v28 reader in the
  rotation. Paired ratios against v28 ranged from 0.95× to 1.42×.
  The wider date range lost about 5% to v28. All four cases exceeded
  2× against DuckDB on paired medians.
- [The input distribution](../buckets/README.md#page-view-workload)
  matters. Only four of 325 row groups can contain counter 62. All
  matching events fall on one day. This limits useful parallelism and
  makes a single date range a weak test of more general workloads.

## Validation and reproduction

The [test suite](validation.log) passed 2,897 table cases, 399 floating
point checks, 168 stdin cases, nine SQL templates and 612 damage probes
with no unexpected outcomes. The [Apache matrix](apache.tsv) retains
the previous coverage and rejects all 23 malformed samples. The input
contract still requires trusted files.

A trial initially reused X8 for the early mask cursor. It passed both
COUNT reports and broke multi-page SUM. The final build preserves X8
through both byte decoding entries. [Static checks](../../../tests/check_predicates.py)
verify both saves and the restore. The [fixtures](../../../tests/column_filters.py)
include 1,024 predicates, 64 different predicate columns, reordered files,
sparse masks, three schedules, a winning NULL group, ties, late OR after
an empty selection and a damaged page that only a middle clause can prune.

With the local packer, Python environment, Docker image, DuckDB 2.0.1
Linux ARM64 binary and original shards numbered 0–99 in `.build/real/hits`,
run the following from the project directory.

```sh
bash benchmarks/predicates.sh all
```

Use `checks` for the test suite and full group comparisons, `timings`
for release measurements and `stages` for the earlier experiments.
The runner writes a fresh directory under `.build`. The Apache
compatibility matrix uses the separate `benchmarks/apache.sh` driver.
