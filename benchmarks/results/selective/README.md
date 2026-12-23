# Selective joins and the first string controls

[Timing tables](tables.md) · [Join checks](final-checks.log) · [Hint checks](hint.log) · [Plan](../../../PLAN.md)

## Join decision

Keep the predicate check. Before workers start, the parent evaluates the
fact key predicate on the occupied dimension keys. It stops after 16,384
possible matches. The first occupied-list entry has already been reused
for the count, so it conservatively allows one match for that entry.
Only the Linux page preparation decision uses this bound. The join keeps
all its normal predicate, NULL, multiplicity and overflow checks.

With 4,194,304 random fact rows, 131,072 dimension keys and fk below 10,
global latency fell from 25.86 to 23.10 ms and grouped from 25.15 to
23.82 ms. DuckDB 2.0.1 took 32 ms in both cases. With all keys eligible
the global median was 35.08 ms versus 36.52 previously. The paired
ratio of 1.01× suggests little change there. At the 16,384 cutoff the
new path was slightly slower. The cutoff remains a heuristic.

| Ten eligible keys | Prior sampled PSS MiB | Current sampled PSS MiB |
|---|---:|---:|
| Global | 220.8, 231.7 | 96.1, 99.7 |
| Grouped | 204.4, 196.9 | 63.4, 79.4 |

Each value is the maximum of only 3–5 snapshots, covering 8–9 live
processes. The change is consistent with avoiding eight 16 MiB hash
commitments. Snapshots are lower bounds. See the [first baseline](final-old-memory-selectivity.csv),
[first reader](final-memory-selectivity.csv), [repeat baseline](verify-old-memory-selectivity.csv)
and [repeat reader](verify-memory-selectivity.csv). For sparse keys,
even a few matches can touch many pages. For a broad predicate with few
actual hits the full commitment can still occur.

The [paired-load experiment](../../../experiments/paired-loads.hex)
loaded count, wide sum and extrema before updating them. In two passes
it won nine of fourteen large random global rounds but only four of
fourteen grouped hot rounds and four of fourteen taxi rounds. The
ClickBench paired ratio was 1.02×. Keep the existing loop. Revisit it
only with a stronger mechanism or better profiling evidence.

## String baseline

The unchanged v14 single-table reader ran five bytewise predicates
against original ClickBench files, aggregating ResolutionWidth. The
DuckDB SQL uses BLOB comparison. Every answer matched. See [serial SQL](final-time-strings.log)
and [parallel SQL](final-time-strings8.log). The CSV label `join` is the
shared harness's name for ZeroLang. These five queries have no join.

| Filter | Distinct values on shard 0 | Matching rows on shard 0 |
|---|---:|---:|
| MobilePhoneModel = iPad | 31 | 18,182 |
| UTMSource = ad_cpamarketin | 33 | 1,653 |
| SearchPhrase != empty | 18,316 | 69,354 |
| URL = empty | 275,494 | 265 |
| Title != empty | 73,970 | 935,718 |

URL equality was slowest relative to DuckDB on one and eight shards.
On eight shards it took 129.93 versus 79 ms. Title took 210.70 versus
245 ms. The columns differ in selectivity, lengths and encoding mix.
This comparison cannot isolate the cause. All five columns had zero
NULLs on shard 0. Add controlled nullable fixtures and compare the same
operators on the same column before choosing a string optimization.

## Protocol

Run `benchmarks/join.sh selective` and `benchmarks/join.sh strings`
twice with the Linux ARM64 DuckDB CLI and existing ClickBench shards.
Each pass discards one warmup and compares seven measured rounds with
resident DuckDB. Timings include reader process startup. Speed ratios
are medians of paired rounds. The broad join control has one pass.
One thread reads one million rows and eight threads read eight million,
so these are independent throughput controls. The VM exposes no physical
cache counters. Very short CLI times have millisecond precision.
