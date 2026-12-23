# DOUBLE, grouped measures and exact distinct rescans

[Plan](../../../PLAN.md) · [Reader syntax](../../../README.md#float-and-double-measures) · [Memory map](../../../engine/MEMORY.md#independent-columns) · [All warm timings](tables.md)

## Original NYC taxi files

Eight yellow taxi files from January–August 2024 contain 26,388,179 rows.
The fare and tip queries select payment type 1. Grouped queries use pickup
zone. The distance query selects pickup zone 132. The reader and DuckDB
both materialize all results, including both averages for paired measures.

| Eight workers | ZeroLang ms | DuckDB 2.0.1 ms | Median paired speedup |
|---|---:|---:|---:|
| Fare | 42.84 | 74.77 | 1.68× |
| Fare and tip | 64.96 | 146.45 | 1.91× |
| Distance | 41.29 | 59.79 | 1.45× |
| Fare by zone | 77.79 | 146.00 | 1.80× |
| Fare and tip by zone | 125.14 | 225.55 | 1.77× |

The [final comparison](mask.csv) rotates the current reader, the
[eager load control](../../../experiments/double-eager.hex) and DuckDB.
The final scalar path skips eight unselected rows when possible. It
checks validity before loading an optional value, including a leading NULL.
Distance improved by 4% serially and 7% in parallel against eager loads.
The dense serial pair was flat. The grouped path did not change and
its eight-worker medians moved by 7–8%, so small parallel differences
are inconclusive. None of the ten paired medians met 2×. Earlier stages
are [scalar](first.csv), [paired groups](group.csv) and [before mask
skips](release.csv). Each log identifies the tested reader.

In a [January serial check](accuracy.log), both engines counted 2,319,046
card payments. ZeroLang printed 43035538.9200000017, which parses as
the same binary64 as DuckDB fsum's 43035538.92. Ordinary DuckDB sum
returned 43035538.920003496 in that run. Retaining the TwoSum residual
also recovers one for the sequence 1e16, 1, -1e16 across files. This
improves that case without making arbitrary sums exact. Integer and
DECIMAL averages retain the numerator and denominator. DOUBLE averages
are numeric. [The checker](../../double_check.awk) requires matching
group keys, counts, NULLs and numeric extrema. Only sums and means have
an absolute error allowance of 1e-10 × (1 + |reference|).

## Exact grouped distinct

In eight-shard tests, [one](mem1.csv), [two](mem2.csv) and [four](mem4.csv)
passes used the following sampled peak proportional set sizes, in MiB.

| Query | One | Two | Four | [DuckDB](duck.csv) |
|---|---:|---:|---:|---:|
| Q11 mobile model | 105 | 71 | 102 | 182 |
| Q14 search phrase | 219 | 165 | 142 | 402 |

The sampler walks the entire process tree, including grandchildren.
Samples are separate from timing and some short runs had only five
observations. They include mapped files and can miss peaks. Q14 one-pass
latency varied from 317 to 867 ms across measured rounds. The isolated
two-pass run was faster here. The more useful comparison is the rotated
100-shard experiment below.

### 99,997,497 rows

Both [the first run](large.csv) and [the final rerun](large-final.csv)
verified the complete requested top ten keys and counts for Q11 and Q14
on 100 original shards. The only intervening engine change was to the
scalar DOUBLE loop, unused by these queries. Each run rotates three fresh
processes over a warmup and three measured rounds. DuckDB has eight
threads, a 1,500 MB buffer limit and a temporary volume. ZeroLang uses
eight workers. Each trial includes startup and CSV output. The raw
`baseline` label means one pass and `join` means two passes.

| Median ms | One pass | Two passes | DuckDB |
|---|---:|---:|---:|
| Q11 first run | 273 | 441 | 300 |
| Q11 final | 290 | 622 | 485 |
| Q14 first run | 2,254 | 3,447 | 1,794 |
| Q14 final | 3,566 | 3,654 | 2,064 |

One pass led both Q11 runs. DuckDB led both Q14 runs. Q14 one-pass
elapsed time ranged from 1.82 to 3.59 seconds on the final reader, and
one Q11 sample reached 818 ms. Avoid a precise scaling claim from this VM.
These checks cover the requested top ten, without comparing the entire
100-shard group set.

### Capacity and disk spill

In the [capacity exercise](capacity.log), 900,000 distinct strings with
a shared 1 KiB prefix exceeded the byte arena. A single pass returned
status 2 and no bytes. Two passes returned the ten known keys with counts
11 down to 2 in serial, file and row-group modes. Partition ownership is
by group key. A single oversized group can still exceed the pair limit.
Use rescans for capacity and keep the default at one pass.

The [DuckDB spill control](spill.csv) used the same eight-shard Q14,
eight threads and an anonymous Docker volume for temporary data. Median
profiled query latency over four measured runs rose from 121 ms at a
768 MB memory limit to 165 ms at 160 MB. Peak temporary directory size
went from zero to 19–28 MB. The answers matched the two-pass reader.
The two-pass reader took 336 ms in the [ordinary timing harness](q2.csv).
DuckDB profiles exclude startup, and the buffer limit differs from
process memory. The volume can benefit from filesystem cache. This
compares available ways to finish the query under pressure. It does
not isolate storage device latency or predict a ZeroLang spill implementation.
The engine remains read-only and has no automatic spill.

## Writer and numerical validation

[Regression log](validation.log) covers 124 floating-point cases with 95
round trips, 168 reader cases, 2,597 table cases, nine SQL checks and 612
damage probes. The paired group boundary test accepts 131,072 non-NULL
keys plus NULL and rejects one more key. The [writer cases](../../../tests/writer.py)
check V1/V2, dictionary and PLAIN, three codecs, corrupt checksums,
reordered fields up to 1,024 wide, and drift on unused columns. The reader
still expects supported encodings and trusted inputs.

The [Apache rerun](apache.tsv) covers all 110 files at revision
`dd09f3582a7aa86ad6cc6d8445972c845b7b9698`. Six integer projections
matched, 31 integer projections were rejected, 47 files lacked a selected
integer, three had oracle errors and all 23 bad_data files were rejected.
The two newly accepted V1 checksum files initially produced
[disagreements](apache-default.tsv). On both, DuckDB 2.0.1 returned
zero rows for IS NOT NULL with its default plan, even though count(a)
was 5,120 without that predicate. [Disabling filter pushdown](oracle.csv)
or materializing the projection first produced 5,120 rows and sum
43,118,090,240, agreeing with ZeroLang. Disabling statistics propagation
alone still returned zero. This isolates the observed behavior to the
pushed-down path on these inputs. The Apache oracle now materializes all
integer projections before filtering. All performance runs retain the
ordinary DuckDB optimizer. A [later check](../../../BUGS.md) isolated
the discrepancy to contradictory all-NULL flags in the page indexes.

## Reproduction

Use Linux ARM64 with Docker, the Linux DuckDB 2.0.1 CLI in `.build`,
the original taxi and ClickBench Parquet files under `.build/real`,
and the pinned Apache snapshot in `.build/parquet-testing`. Run from
the project root with the existing ZeroLang tool and Python environment.

```sh
bash benchmarks/table.sh
bash benchmarks/double.sh all
```

The [runner](../../double.sh) accepts `taxi` or `groups` for a subset.
Ordinary trials use read-only inputs, disabled networking, a 3 GiB
container and a resident DuckDB CLI against fresh reader processes.
Each side writes CSV before the timer stops. Results are checked outside
the timer. The tables show seven measured rounds after one warmup.
Ratios are medians of paired times. Raw CSV calls the reader `join`
for historical reasons. Every query here uses one logical table.
