# Filtered integer inner join

[Implementation](../../../engine/join.hex) · [Cases](checks.log) · [Static gate](layout.log) · [SQL, outputs and hashes](paired.log) · [Raw trials](paired.csv) · [Memory](memory.csv)

The first implementation returns a global aggregate. It uses a hash table
of dimension multiplicities and accumulates matching facts by key. For a
key with D dimension rows and F fact rows, the result includes D × F rows,
D times the non-null fact count and D times the fact sum. Unmatched and
NULL keys contribute nothing. It never expands the joined row pairs.
This optimization requires a fact-only measure and predicates on the keys.

## Linux ARM64 results

| Case | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang | Wins | Peak PSS MiB |
|---|---:|---:|---:|---:|---:|
| taxi1 | 318.22 | 342.00 | 1.06× | 4/7 | 32.5 |
| taxi | 66.29 | 75.00 | 1.12× | 7/7 | 169.8 |
| taxi_dup | 70.58 | 118.00 | 1.51× | 7/7 | 172.4 |
| hits | 17.90 | 33.00 | 1.84× | 7/7 | 136.1 |
| click | 189.33 | 214.00 | 1.24× | 7/7 | 143.5 |
| sf1 | 24.86 | 42.00 | 1.70× | 7/7 | 107.9 |
| sf10 | 216.76 | 264.00 | 1.24× | 6/7 | 307.7 |
| skew | 205.54 | 277.00 | 1.36× | 7/7 | 109.2 |
| skew_dup | 204.68 | 373.00 | 1.82× | 7/7 | 114.2 |

DuckDB 2.0.1 ran in a resident CLI in the same 3 GiB Docker VM on Apple
Silicon. Each reader run includes a new process, dimension build, fact
scan, merge and output. Each case has one discarded warm-up and seven
alternating measured rounds. Timings are medians. Speedups are medians
of within-round ratios. Wins count rounds faster than DuckDB. The CLI
reports millisecond precision. Ordered CSV must agree on every run.
The [pilot](pilot/paired.csv) preceded an additional empty argument check.
The two runs produced identical query results.

The [generated dimensions](../../../tests/join_fixtures.py) contain 266
zone keys, 100 region keys or 11 discount keys. Duplicate variants repeat
key k exactly 1 + k mod 4 times and add one NULL. These are synthetic
dimensions joined to the original 12 yellow taxi shards, the first eight
or all 100 ClickBench files, or the [scaled lineitem projections](../prejoin/README.md).
They test a small build side. They do not establish performance for a
large dimension or an arbitrary join. The join has been timed only in the
Linux VM. Worker placement is unpinned.

Taxi1 uses one worker. The other cases use eight workers and parallel
DuckDB threads. Skew and skew_dup use shared row-group claims. The other
parallel cases use file claims. The [memory pass](memory.log) samples
the sum of parent and worker proportional set sizes, including mapped
file pages. Shared pages are apportioned across processes. The reader
was sampled separately from timing. Peaks are approximate, especially
for short queries. DuckDB memory was not sampled.

## Findings

With duplicate discounts, the logical result grew from 43,625,954 to
109,069,646 rows while both skewed queries took about 205 ms. The cost
of multiplying counts once per matched key is small compared with the
fact scan. The spread between the two serial taxi runs and the short
eight-shard queries warrants caution about small speed differences.
No final case reached a median 2× over DuckDB.

The [test suite](../../../tests/join_fixtures.py) includes collisions,
different key widths, repeated paths, long runs, NULLs on both sides,
absent keys, empty matches, large signed sums, malformed modes, failed
shards, and the dimension limit. Three cases use a closed-form oracle for
4.9 billion equal-key pairs. Ordinary successful cases use DuckDB SQL.
The 150,000-key fact fixture exercises early rejection of unmatched keys
beyond the build table's 131,072-key limit.

## Reproduce

Run `benchmarks/join.sh` for the regression suite. Prepare the public
files, CLI and lineitem projections as in the [single-table report](../prejoin/README.md).
Then run `benchmarks/join.sh full`. Regenerate this table with
`.venv/bin/python benchmarks/join_report.py benchmarks/results/join`.
