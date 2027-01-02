# How sensitive are the wins to the data?

**The scan lead held up on a new dataset. The join lead depended heavily on the keys.**
ZeroDuck had the lowest median on 14 of 16 power-data scans and four of
14 join cases. Iceblood led two scans and ten joins. DuckDB led none of
these fresh-process tests. In the separate spacing experiment, DuckDB finished ahead
of ZeroDuck on both high-collision layouts. Treat these as results for a few controlled workloads.
They do not estimate a win rate across analytical SQL.

[Interactive comparison](https://kamikaz1k.github.io/zeroduck/benchmarks.html#controls) ·
[Frozen protocol](../../hosted/HOLDOUT.md) · [First run](https://github.com/kamikaz1k/zeroduck/actions/runs/53220417006) ·
[Raw measurements](recordings/) · [All medians](history.json)

## Method

We committed the [test design](https://github.com/kamikaz1k/zeroduck/blob/e119e33/benchmarks/hosted/HOLDOUT.md)
before collecting timings. The same 74,204-byte ZeroDuck `text` binary
(`50a899f2`), DuckDB 2.0.1 and Iceblood 0.5.0 ran serially in a four-CPU,
5 GiB cgroup with swap and networking disabled on a GitHub-hosted Linux
ARM64 Neoverse-N2 machine. Timing starts before fork and includes process
startup, CLI configuration, SQL, CSV output and exit. ZeroDuck ran directly
with pre-bound file paths. Its public shell adds separate costs. The two
other CLIs resolve the files inside SQL. These are local reads.

[Independent arithmetic](../../hosted/fixtures.py) on the source values
gave the expected results. Each writer output was read back and checked
against its source table. Every tested file, query and expected answer was
[pinned](../../hosted/catalog.json). We checked every engine before timing,
then used each of the six possible engine orders twice. Each cell gives
the median of 12 launches in milliseconds. **All 1,080 measured results
agreed** across the 30 cases. No timeouts, unsupported cases, missing
results or incorrect answers in this set.

## New readings, different compression

[Individual Household Electric Power Consumption](https://doi.org/10.24432/C58K54)
by G. Hebrail and A. Berard, UCI Machine Learning Repository (2006),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted
2,075,259 minute readings to Parquet in source order. The projection uses
integer watts, original date bytes and a combined date/time byte string.
We retained all 25,979 missing power readings. We wrote eight files per
layout, accepting normal writer dictionary fallback. Each layout tests
the same four SQL statements.

| Query | Encoding | ZeroDuck | DuckDB | Iceblood |
|---|---|---:|---:|---:|
| Filter and aggregate ≥ 1 kW | Snappy, plain | 4.88 | 40.45 | 10.53 |
| | Snappy, dictionary | 2.61 | 42.94 | 9.06 |
| | Zstandard, plain | 5.41 | 43.13 | 11.35 |
| | Zstandard, dictionary | 3.66 | 43.45 | 9.93 |
| Distinct watts | Snappy, plain | 13.45 | 43.83 | 11.35 |
| | Snappy, dictionary | 4.87 | 43.07 | 8.34 |
| | Zstandard, plain | 15.80 | 46.64 | 12.03 |
| | Zstandard, dictionary | 5.63 | 43.75 | 9.16 |
| Distinct dates | Snappy, plain | 12.67 | 54.11 | 20.74 |
| | Snappy, dictionary | 3.85 | 40.61 | 8.60 |
| | Zstandard, plain | 13.06 | 55.20 | 22.40 |
| | Zstandard, dictionary | 3.44 | 41.07 | 8.36 |
| Timestamp contains '2009' | Snappy, plain | 10.01 | 67.65 | 41.43 |
| | Snappy, dictionary | 13.02 | 72.55 | 69.51 |
| | Zstandard, plain | 14.40 | 70.81 | 44.10 |
| | Zstandard, dictionary | 18.60 | 75.55 | 72.42 |

**Encoding alone reversed the integer DISTINCT ranking** on both codecs.
For Zstandard, Iceblood beat ZeroDuck in 11 of 12 paired rounds with
plain integers. ZeroDuck beat Iceblood in all 12 with dictionaries.
Dictionaries helped count repeated dates, but made the nearly unique
timestamp search slower. A gain on short repeated strings does not
predict the same gain on longer high-cardinality strings. These short
queries include startup and do not measure sustained service throughput.

## Identical join answers, different physical routes

1,048,576 fact rows, 65,537 non-NULL keys in the dimension. The first six
layouts produce the same 988,477 matches and the same 24 groups. Only the
last layout changes the distribution and adds unequal duplicates. All
three engines received the same plain uncompressed INT64 files.

| Layout | ZeroDuck scalar | DuckDB scalar | Iceblood scalar | ZeroDuck grouped | DuckDB grouped | Iceblood grouped |
|---|---:|---:|---:|---:|---:|---:|
| Consecutive | 8.65 | 56.54 | 14.06 | 10.43 | 58.41 | 14.74 |
| Span 131,072 | 10.39 | 49.64 | 14.17 | 11.56 | 51.58 | 15.27 |
| Span 131,073 | 41.44 | 48.45 | 14.32 | 42.87 | 50.87 | 15.21 |
| Stride 65,537 · 15 files | 182.00 | 57.47 | 20.40 | 180.72 | 60.25 | 21.08 |
| Stride 65,537 · 16 files | 184.12 | 55.85 | 19.99 | 182.84 | 58.80 | 21.11 |
| Stride 65,537 · 17 files | 186.32 | 56.28 | 20.02 | 186.74 | 59.38 | 20.93 |
| Skew and duplicates | 79.28 | 77.32 | 23.30 | 78.93 | 82.33 | 24.01 |

**Changing one key exposed a discontinuity.** Span is maximum minus
minimum plus one. Moving the final key one position further apart sends
ZeroDuck from a [bounded lookup](../../../engine/sql/join/bounded.hex#L38-L43)
to general hashing. The scalar median rose about 4×. The difference from 15 to 17 files was about 2% on the stride test.
A second VM helps separate this threshold from the choice of stride.

## Follow-up on a separate machine

[Plan](../../hosted/SPACING.md) · [Run](https://github.com/kamikaz1k/zeroduck/actions/runs/53221400027) ·
[Recording](spacing/recordings/) · [All 18 medians](spacing/history.json) ·
[Bucket model](spacing/buckets.json)

This is a post-hoc diagnostic. All **648 timed answers matched** on
a second Neoverse-N2 with the same limits and 16 fact files. The key
mapping changed, preserving NULLs, misses, matches and groups. Random
layouts use the same pseudorandom set of values and differ in key order.

| Mapping | ZeroDuck scalar | DuckDB scalar | Iceblood scalar | Starting slots used by ZeroDuck’s fallback |
|---|---:|---:|---:|---:|
| Consecutive | 8.88 | 58.62 | 14.55 | Range |
| Span 131,072 | 11.53 | 51.73 | 15.26 | Lookup |
| Span 131,073 | 46.51 | 51.57 | 15.22 | 65,537 |
| Stride 3 | 46.93 | 52.15 | 15.34 | 65,537 |
| Stride 257 | 49.42 | 59.82 | 19.67 | 52,074 |
| Stride 65,535 | 207.46 | 61.67 | 22.75 | 6,161 |
| Stride 65,537 | 197.96 | 59.31 | 21.24 | 6,161 |
| Random, sorted | 50.74 | 60.24 | 22.03 | 58,047 |
| Random, shuffled | 49.31 | 60.75 | 21.76 | 58,076 |

The timings expose two effects.

1. **General hashing costs more even with good distribution.** Just above
   the direct lookup threshold all 65,537 keys start in different slots.
   The fallback still does extra work. Iceblood leads here. ZeroDuck
   still beats DuckDB in these two random layouts.
2. **Regular patterns can also collide.** The table has 262,144 slots.
   We replayed the [actual hash](../../../engine/join-by.hex#L2098-L2102)
   and [linear probe](../../../engine/join-by.hex#L2137-L2142) against the
   synthetic keys. The two slow strides put up to 64 distinct keys at the
   same starting slot. A model searching the full dimension from scratch
   for every non-NULL fact visits about 287 slots per lookup at stride
   65,537 and 1.18 for random keys. Actual workers also have private tables,
   so the model does not count the executed probes or CPU cache misses.

**Next experiment.** Test a general integer mixer under a frozen budget.
Removing half the difference between stride 65,537 and the shuffled case
would save about 74 ms (38%) per scalar query on the second VM. The scenario assumes the new hash adds negligible overhead. Keep the existing dense paths.
Require neutral results for random keys and the primary queries. Even
eliminating the stride penalty would leave Iceblood ahead on random keys.
Treat the general fallback as a separate problem.

See the [hosted runbook](../../hosted/README.md) to regenerate and verify
the fixtures, timings and model. The controlled changes show sensitivity
to layout. They cannot establish that the code is tuned to a benchmark
name or predict performance on a production workload.
