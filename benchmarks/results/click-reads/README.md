# ClickBench read coverage

[Upstream DuckDB SQL](https://github.com/ClickHouse/ClickBench/blob/main/duckdb/queries.sql) · [Run the suite](../../clickbench.sh) · [SQL and argv](../../click_reads.sh) · [Validation](validation.log)

Numbers are one-based positions in the 43-query DuckDB file reviewed
on 2026-12-21. These are local Parquet comparisons on original ClickBench
shards. They have no official leaderboard score. The matched queries
use the positional interface and reproduce the indicated result shapes.
The string output uses a lossless hex wrapper on both sides.

## Checked timings

| Query | Rows | Workers | ZeroLang ms | DuckDB ms | Paired DuckDB / ZeroLang |
|---|---:|---:|---:|---:|---:|
| Q2 nonzero ad engine | 8M | 8 | 4.87 | 8.91 | 1.84× |
| Q8 ad engine frequencies | 8M | 8 | 6.42 | 12.97 | 1.90× |
| Q21 URL contains google | 8M | 8 | 165.82 | 237.17 | 1.74× |
| Model top ten, derived | 8M | 8 | 13.13 | 11.40 | 0.96× |
| Q13 top ten nonempty phrases | 1M | 1 | 23.85 | 12.39 | 0.51× |
| Q13 top ten nonempty phrases | 1M | 8 | 29.85 | 13.44 | 0.44× |
| Q2, count checkpoint | 99,997,497 | 8 | 87.34 | 89.75 | 1.17× |
| Q8, count checkpoint | 99,997,497 | 8 | 69.16 | 86.92 | 1.29× |
| Q21, count checkpoint | 99,997,497 | 8 | 11,690.38 | 15,046.30 | 1.18× |

[Final counts](final-columnsClick8.csv) · [Final keys](final-columnsClickKeys.csv) · [Full run](count-columnsClick100.csv) · [Earlier eight-shard control](count-columnsClick8.csv)

The full run used the [count checkpoint](../../../experiments/count.hex)
before shared byte grouping. Its [log](count-columnsClick100.log) identifies
the measured executable as /bench/count. The first hash is the default
reader printed by the common harness before selecting that checkpoint.
The [final key log](final-columnsClickKeys.log) and [final count log](final-columnsClick8.log)
record the shipped reader. The full URL run varied from 4.01 to 20.80 s
for the reader and 8.00 to 24.10 s for DuckDB. The VM and mounted files
make a precise scaling claim premature.

Each case alternates a fresh reader process and a resident DuckDB 2.0.1
CLI in the same Linux ARM64 container, with a 3 GiB memory limit. Time
includes full CSV output into tmpfs. All results must compare byte for
byte. The harness calls the table arm `join` for historical reasons.
Discard round zero, report medians of seven timings and separately of
the seven paired ratios. DuckDB uses binary_as_string on these files.
Frequency ties are unspecified. These top tens matched in every round.
Use `bash benchmarks/clickbench.sh` for the short run or add `full`
to include all shards. The runner requires the CLI and original inputs.

## What to track next

| ClickBench positions | Capability and next test |
|---|---|
| Q1, Q3–4, Q7, Q30 | Metadata count, independently selected aggregates, date extrema and many expressions. Test Q3 before expanding arithmetic. |
| Q2, Q8, Q21 | Keep as fast controls for filtering, ranking and substring search. |
| Q5–6, Q9–12, Q14 | Exact distinct values globally and by group. Start with Q5 and Q11. The model frequency control counts visits, so it cannot stand in for Q11. |
| Q13, Q16, Q34–35 | High-cardinality frequency ranking. Scale Q13 before attempting user IDs and long URLs. |
| Q15, Q17–19, Q31–33, Q36 | Composite and computed keys. Q15 adds one integer to the phrase key. |
| Q20, Q24–27 | Returning rows and top N by one or more projected values. These need a separate result path. |
| Q22–23, Q28–29 | String extrema, negative matching, length aggregates, HAVING and regex extraction. Q22 joins existing filters to a missing string minimum. |
| Q37–43 | More predicate columns, typed date ranges, minute buckets, composite keys and OFFSET. Start with Q37/Q38 for realistic page-view reports. |

## Findings and limits

The first shard contains 18,316 distinct phrase values and two row groups.
The eight-shard set contains 725,148 values, above the 131,072 group limit.
[The capacity check](limit.log) requires failure with no partial output.
LIMIT runs after the global merge. It does not bound intermediate groups.
An explicit byte key currently causes a separate decode after filtering,
even for the same column. Every decoded key may enter the shared directory.
Profile both costs before choosing a memory strategy. A single shard with
only two row groups can keep at most two scan workers busy.

The [memory audit](../../../engine/MEMORY.md#shared-byte-grouping) describes
shared publication, record limits and output encoding. [Fixtures](../../../tests/column_filters.py)
exercise different dictionary orders, nullable keys, binary payloads, long
keys, multiple codecs and limits after merge. The input contract remains
restricted to trusted Parquet files.
